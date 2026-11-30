from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from recipes.models import Ingredient, IngredientSynonym, Recipe
from recipes.serializers import (
    RecipeDetailSerializer,
    RecipeListSerializer,
    RecommendationRequestSerializer,
)
from recipes.services.matcher import get_ai_mode
from recipes.services.recommender import recommend_recipes


@api_view(["GET"])
def health_check(request):
    """Return service status, AI availability mode, and catalog counts."""
    return Response(
        {
            "status": "ok",
            "ai_mode": get_ai_mode(),
            "recipe_count": Recipe.objects.count(),
            "ingredient_count": Ingredient.objects.count(),
        }
    )


@api_view(["GET"])
def list_ingredients(request):
    """Return canonical ingredient names for autocomplete, optionally filtered by ?q=."""
    query = (request.query_params.get("q") or "").strip().lower()

    if not query:
        names = list(Ingredient.objects.values_list("name", flat=True))
        return Response({"ingredients": names})

    direct_names = set(
        Ingredient.objects.filter(name__icontains=query).values_list("name", flat=True)
    )
    synonym_targets = set(
        IngredientSynonym.objects.filter(alias__icontains=query).values_list(
            "ingredient__name", flat=True
        )
    )
    combined = sorted(direct_names | synonym_targets)
    return Response({"ingredients": combined})


@api_view(["POST"])
def recommendations_view(request):
    """Validate pantry items + filters and return ranked recipe recommendations."""
    serializer = RecommendationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated = serializer.validated_data
    result = recommend_recipes(
        user_items=validated["ingredients"],
        filters=validated.get("filters") or {},
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["GET"])
def list_recipes(request):
    """Browse and filter all recipes in the catalog."""
    queryset = Recipe.objects.all()

    query = (request.query_params.get("q") or "").strip()
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    difficulty = (request.query_params.get("difficulty") or "").strip()
    if difficulty in {"Easy", "Medium", "Hard"}:
        queryset = queryset.filter(difficulty=difficulty)

    max_time_raw = (request.query_params.get("max_time") or "").strip()
    if max_time_raw:
        try:
            max_time = int(max_time_raw)
            if max_time < 1:
                raise ValueError
        except ValueError:
            return Response(
                {"max_time": ["Must be a positive integer."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        queryset = queryset.filter(cooking_time_mins__lte=max_time)

    serializer = RecipeListSerializer(queryset, many=True)
    return Response({"recipes": serializer.data})


@api_view(["GET"])
def recipe_detail(request, recipe_id):
    """Return full recipe details, steps, and ingredient quantities."""
    recipe = get_object_or_404(
        Recipe.objects.prefetch_related("recipe_ingredients__ingredient"),
        pk=recipe_id,
    )
    serializer = RecipeDetailSerializer(recipe)
    return Response(serializer.data)
