from django.db import models


class Ingredient(models.Model):
    """Canonical ingredient stored in trimmed lowercase (e.g., 'bell pepper')."""

    CATEGORY_CHOICES = [
        ("vegetable", "Vegetable"),
        ("fruit", "Fruit"),
        ("grain", "Grain"),
        ("protein", "Protein"),
        ("dairy", "Dairy"),
        ("spice", "Spice"),
        ("pantry", "Pantry"),
    ]

    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="pantry")

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.name = self.name.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class IngredientSynonym(models.Model):
    """Alternative everyday or regional name mapped to a canonical Ingredient."""

    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name="synonyms",
    )
    alias = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["alias"]

    def save(self, *args, **kwargs):
        self.alias = self.alias.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.alias} -> {self.ingredient.name}"


class Recipe(models.Model):
    """A practical home-cooked dish with steps, timing, and difficulty."""

    DIFFICULTY_CHOICES = [
        ("Easy", "Easy"),
        ("Medium", "Medium"),
        ("Hard", "Hard"),
    ]

    title = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    instructions = models.TextField(help_text="Step-by-step instructions separated by newlines.")
    cooking_time_mins = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default="Easy")
    servings = models.PositiveIntegerField(default=2)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class RecipeIngredient(models.Model):
    """Connects a Recipe and Ingredient with quantity and required/optional flag."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients",
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients",
    )
    quantity = models.CharField(max_length=80, blank=True)
    is_optional = models.BooleanField(default=False)

    class Meta:
        unique_together = ("recipe", "ingredient")
        ordering = ["is_optional", "ingredient__name"]

    def __str__(self):
        tag = "optional" if self.is_optional else "required"
        return f"{self.recipe.title}: {self.ingredient.name} ({tag})"
