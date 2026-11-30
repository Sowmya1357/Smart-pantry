"""
Ingredient matching service:
- Tier 1: Exact and normalized text match against canonical Ingredients.
- Tier 2: Controlled lookup against IngredientSynonym aliases.
- Tier 3: Optional Hugging Face semantic similarity (plugged in during WBS 4.1-4.2).
"""

import re
from recipes.models import Ingredient, IngredientSynonym


def get_ai_mode() -> str:
    """Return 'active' when Hugging Face matcher is loaded, else 'fallback'."""
    return "fallback"


def normalize_text(text: str) -> str:
    """Lowercase, strip punctuation, and collapse extra spaces."""
    cleaned = re.sub(r"[-,.]+", " ", text.strip().lower())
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


def match_with_ai(normalized_name: str, ingredients_by_name: dict[str, Ingredient]):
    """Hook for Tier 3 AI matching (implemented in WBS 4.1-4.2)."""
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
