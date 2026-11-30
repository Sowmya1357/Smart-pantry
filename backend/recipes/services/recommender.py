"""
Deterministic Python recipe ranking and explanation engine.
"""

from django.db.models import Q
from recipes.models import Recipe
from .matcher import get_ai_mode, resolve_ingredients


def _build_explanation(coverage_percent: float, r_missing: int, leftovers_used: list[str]) -> str:
    """Create a transparent, beginner-friendly explanation for why a recipe ranked where it did."""
    parts = [f"{coverage_percent:g}% required ingredients matched"]

    if leftovers_used:
        count = len(leftovers_used)
        label = "item" if count == 1 else "items"
        parts.append(f"Uses {count} leftover {label} ({', '.join(leftovers_used)})")

    if r_missing == 0:
        parts.append("All required ingredients available!")
    elif r_missing == 1:
        parts.append("Only 1 ingredient missing")
    else:
        parts.append(f"{r_missing} ingredients missing")

    return " • ".join(parts)


def recommend_recipes(user_items: list[dict], filters: dict | None = None) -> dict:
    """
    Match user ingredients, apply recipe filters, and return ranked recommendations.
    """
    filters = filters or {}
    resolved_map, matched_inputs, unmatched_inputs = resolve_ingredients(user_items)

    if not resolved_map:
        return {
            "ai_mode": get_ai_mode(),
            "matched_inputs": matched_inputs,
            "unmatched_inputs": unmatched_inputs,
            "recommendations": [],
        }

    queryset = Recipe.objects.prefetch_related("recipe_ingredients__ingredient")

    difficulty = (filters.get("difficulty") or "").strip()
    if difficulty in {"Easy", "Medium", "Hard"}:
        queryset = queryset.filter(difficulty=difficulty)

    max_time = filters.get("max_time")
    if max_time is not None:
        queryset = queryset.filter(cooking_time_mins__lte=max_time)

    search = (filters.get("search") or "").strip()
    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )

    recommendations = []

    for recipe in queryset:
        available_ingredients = []
        missing_ingredients = []
        optional_ingredients = []
        leftovers_used = []

        r_total = 0
        r_have = 0
        o_have = 0

        for ri in recipe.recipe_ingredients.all():
            ing = ri.ingredient
            matched_entry = resolved_map.get(ing.id)

            if ri.is_optional:
                is_avail = matched_entry is not None
                optional_ingredients.append(
                    {
                        "name": ing.name,
                        "quantity": ri.quantity,
                        "available": is_avail,
                    }
                )
                if is_avail:
                    o_have += 1
                    if matched_entry["is_leftover"]:
                        leftovers_used.append(ing.name)
            else:
                r_total += 1
                if matched_entry is not None:
                    r_have += 1
                    available_ingredients.append(
                        {
                            "name": ing.name,
                            "quantity": ri.quantity,
                            "matched_from": matched_entry["matched_from"],
                            "match_type": matched_entry["match_type"],
                            "is_leftover": matched_entry["is_leftover"],
                        }
                    )
                    if matched_entry["is_leftover"]:
                        leftovers_used.append(ing.name)
                else:
                    missing_ingredients.append(
                        {
                            "name": ing.name,
                            "quantity": ri.quantity,
                        }
                    )

        # Exclude recipes with zero matching ingredients
        if r_have == 0 and o_have == 0:
            continue

        r_missing = r_total - r_have
        l_used = len(leftovers_used)

        if r_total == 0:
            coverage_percent = 100.0 if o_have > 0 else 0.0
        else:
            coverage_percent = round((r_have / r_total) * 100, 1)

        score = round(
            coverage_percent + (12 * l_used) + (3 * o_have) + (1.5 * r_have) - (8 * r_missing),
            1,
        )

        recommendations.append(
            {
                "id": recipe.id,
                "title": recipe.title,
                "description": recipe.description,
                "cooking_time_mins": recipe.cooking_time_mins,
                "difficulty": recipe.difficulty,
                "servings": recipe.servings,
                "score": score,
                "coverage_percent": coverage_percent,
                "available_ingredients": available_ingredients,
                "missing_ingredients": missing_ingredients,
                "optional_ingredients": optional_ingredients,
                "leftovers_used": leftovers_used,
                "explanation": _build_explanation(coverage_percent, r_missing, leftovers_used),
            }
        )

    recommendations.sort(
        key=lambda item: (
            -item["score"],
            -item["coverage_percent"],
            item["cooking_time_mins"],
            item["title"],
        )
    )

    return {
        "ai_mode": get_ai_mode(),
        "matched_inputs": matched_inputs,
        "unmatched_inputs": unmatched_inputs,
        "recommendations": recommendations,
    }
