"""
Ingredient matching service:
- Tier 1: Exact and normalized text match against canonical Ingredients.
- Tier 2: Controlled lookup against IngredientSynonym aliases.
- Tier 3: Optional Hugging Face (all-MiniLM-L6-v2) semantic similarity with safety guardrails.
"""

import logging
import re
from django.conf import settings
from recipes.models import Ingredient, IngredientSynonym

logger = logging.getLogger(__name__)

AI_SIMILARITY_THRESHOLD = 0.78

CRITICAL_MODIFIERS = {
    "powder",
    "sauce",
    "oil",
    "paste",
    "milk",
    "butter",
    "flour",
    "seeds",
    "vinegar",
    "sweet",
    "flattened",
}

INCOMPATIBLE_PAIRS = {
    frozenset({"sweet potato", "potato"}),
    frozenset({"coconut milk", "milk"}),
    frozenset({"almond milk", "milk"}),
    frozenset({"peanut butter", "butter"}),
    frozenset({"green chili", "bell pepper"}),
    frozenset({"black pepper", "bell pepper"}),
    frozenset({"raw rice", "cooked rice"}),
}


class _AIMatcherState:
    """Lazy-loaded singleton holding the Hugging Face model and cached ingredient vectors."""

    def __init__(self):
        self.load_attempted = False
        self.available = False
        self.model = None
        self.canonical_names: list[str] = []
        self.canonical_embeddings = None

    def reset(self):
        self.load_attempted = False
        self.available = False
        self.model = None
        self.canonical_names = []
        self.canonical_embeddings = None

    def ensure_loaded(self, canonical_names: list[str] | None = None) -> bool:
        if not getattr(settings, "ENABLE_AI_MATCHING", True):
            return False

        if not self.load_attempted:
            self.load_attempted = True
            try:
                from sentence_transformers import SentenceTransformer

                self.model = SentenceTransformer("all-MiniLM-L6-v2")
                self.available = True
            except Exception as exc:
                logger.warning("AI matcher unavailable; using Python fallback mode: %s", exc)
                self.available = False
                self.model = None
                return False

        if not self.available or self.model is None:
            return False

        if canonical_names is None:
            canonical_names = list(Ingredient.objects.values_list("name", flat=True))

        sorted_names = sorted(canonical_names)
        if sorted_names and sorted_names != self.canonical_names:
            try:
                self.canonical_embeddings = self.model.encode(
                    sorted_names,
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )
                self.canonical_names = sorted_names
            except Exception as exc:
                logger.warning("Failed to encode canonical ingredients; falling back: %s", exc)
                self.available = False
                return False

        return self.available


_ai_state = _AIMatcherState()


def reset_ai_cache():
    """Reset cached AI model and embeddings (useful for tests or after re-seeding)."""
    _ai_state.reset()


def get_ai_mode() -> str:
    """Return 'active' when Hugging Face matcher is ready, else 'fallback'."""
    if not getattr(settings, "ENABLE_AI_MATCHING", True):
        return "fallback"
    return "active" if _ai_state.ensure_loaded() else "fallback"


def normalize_text(text: str) -> str:
    """Lowercase, strip punctuation, and collapse extra spaces."""
    cleaned = re.sub(r"[^\w\s]+", " ", text.strip().lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _candidate_forms(normalized: str) -> list[str]:
    """Generate safe singular/plural lookup candidates ordered from most exact to fallback."""
    candidates = [normalized]
    if normalized.endswith("ies") and len(normalized) > 4:
        candidates.append(normalized[:-3] + "y")
    if normalized.endswith("es") and len(normalized) > 3:
        candidates.append(normalized[:-2])
    if normalized.endswith("s") and not normalized.endswith("ss") and len(normalized) > 2:
        candidates.append(normalized[:-1])
    return candidates


def passes_ai_guardrails(user_term: str, candidate_name: str) -> bool:
    """
    Prevent misleading semantic matches such as 'sweet potato' -> 'potato'
    or 'garlic' -> 'garlic powder'.
    """
    norm_user = normalize_text(user_term)
    norm_cand = normalize_text(candidate_name)

    if frozenset({norm_user, norm_cand}) in INCOMPATIBLE_PAIRS:
        return False

    user_tokens = set(norm_user.split())
    cand_tokens = set(norm_cand.split())

    for modifier in CRITICAL_MODIFIERS:
        if (modifier in user_tokens) != (modifier in cand_tokens):
            return False

    return True


def match_with_ai(normalized_name: str, ingredients_by_name: dict[str, Ingredient]):
    """
    Tier 3: Find best semantic ingredient match using all-MiniLM-L6-v2 cosine similarity,
    enforcing threshold >= 0.78 and culinary safety guardrails.
    """
    canonical_names = list(ingredients_by_name.keys())
    if not canonical_names or not _ai_state.ensure_loaded(canonical_names):
        return None

    try:
        query_vec = _ai_state.model.encode(
            [normalized_name],
            normalize_embeddings=True,
            show_progress_bar=False,
        )[0]
        # Embeddings are L2-normalized, so dot product equals cosine similarity.
        similarities = _ai_state.canonical_embeddings @ query_vec
        ranked_indices = similarities.argsort()[::-1]

        for idx in ranked_indices:
            score = float(similarities[idx])
            if score < AI_SIMILARITY_THRESHOLD:
                break
            candidate_name = _ai_state.canonical_names[int(idx)]
            if passes_ai_guardrails(normalized_name, candidate_name):
                return ingredients_by_name.get(candidate_name)
    except Exception as exc:
        logger.warning("AI similarity check failed for '%s': %s", normalized_name, exc)

    return None


def resolve_ingredients(user_items: list[dict]) -> tuple[dict[int, dict], list[dict], list[str]]:
    """
    Resolve raw user pantry items into canonical Ingredient records.

    Returns:
        resolved_map: {ingredient_id: {"ingredient": Ingredient, "matched_from": str, "match_type": str, "is_leftover": bool}}
        matched_inputs: list of resolved input summaries for API transparency
        unmatched_inputs: list of raw ingredient strings that could not be resolved
    """
    ingredients_by_name = {ing.name: ing for ing in Ingredient.objects.all()}
    synonyms_by_alias = {
        syn.alias: syn.ingredient
        for syn in IngredientSynonym.objects.select_related("ingredient").all()
    }

    resolved_map: dict[int, dict] = {}
    matched_inputs: list[dict] = []
    unmatched_inputs: list[str] = []

    for item in user_items:
        raw_name = (item.get("name") or "").strip()
        is_leftover = bool(item.get("is_leftover", False))
        if not raw_name:
            continue

        normalized = normalize_text(raw_name)
        matched_ing = None
        match_type = None

        # Tier 1: Exact / normalized canonical ingredient lookup
        for form in _candidate_forms(normalized):
            if form in ingredients_by_name:
                matched_ing = ingredients_by_name[form]
                match_type = "exact"
                break

        # Tier 2: Controlled synonym dictionary lookup
        if matched_ing is None:
            for form in _candidate_forms(normalized):
                if form in synonyms_by_alias:
                    matched_ing = synonyms_by_alias[form]
                    match_type = "synonym"
                    break

        # Tier 3: Optional Hugging Face semantic matching
        if matched_ing is None:
            ai_match = match_with_ai(normalized, ingredients_by_name)
            if ai_match is not None:
                matched_ing = ai_match
                match_type = "ai"

        if matched_ing is None:
            unmatched_inputs.append(raw_name)
            continue

        matched_inputs.append(
            {
                "input": raw_name,
                "matched_to": matched_ing.name,
                "match_type": match_type,
                "is_leftover": is_leftover,
            }
        )

        if matched_ing.id in resolved_map:
            # Preserve leftover priority if either duplicate entry was marked leftover
            resolved_map[matched_ing.id]["is_leftover"] = (
                resolved_map[matched_ing.id]["is_leftover"] or is_leftover
            )
        else:
            resolved_map[matched_ing.id] = {
                "ingredient": matched_ing,
                "matched_from": raw_name,
                "match_type": match_type,
                "is_leftover": is_leftover,
            }

    return resolved_map, matched_inputs, unmatched_inputs
