from django.contrib import admin
from .models import Ingredient, IngredientSynonym, Recipe, RecipeIngredient


class IngredientSynonymInline(admin.TabularInline):
    model = IngredientSynonym
    extra = 1


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "category")
    search_fields = ("name",)
    list_filter = ("category",)
    inlines = [IngredientSynonymInline]


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("title", "difficulty", "cooking_time_mins", "servings")
    search_fields = ("title", "description")
    list_filter = ("difficulty",)
    inlines = [RecipeIngredientInline]
