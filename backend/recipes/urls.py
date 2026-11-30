from django.urls import path
from .views import (
    health_check,
    list_ingredients,
    list_recipes,
    recipe_detail,
    recommendations_view,
)

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("ingredients/", list_ingredients, name="ingredient-list"),
    path("recommendations/", recommendations_view, name="recommendations"),
    path("recipes/", list_recipes, name="recipe-list"),
    path("recipes/<int:recipe_id>/", recipe_detail, name="recipe-detail"),
]
