from rest_framework import serializers
from recipes.models import Recipe, RecipeIngredient


class PantryItemSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, allow_blank=True)
    is_leftover = serializers.BooleanField(default=False, required=False)


class RecommendationFilterSerializer(serializers.Serializer):
    max_time = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    difficulty = serializers.ChoiceField(
        choices=["", "Easy", "Medium", "Hard"],
        required=False,
        allow_blank=True,
    )
    search = serializers.CharField(max_length=150, required=False, allow_blank=True)


class RecommendationRequestSerializer(serializers.Serializer):
    ingredients = PantryItemSerializer(many=True)
    filters = RecommendationFilterSerializer(required=False)


class RecipeIngredientDetailSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="ingredient.name", read_only=True)

    class Meta:
        model = RecipeIngredient
        fields = ["name", "quantity", "is_optional"]


class RecipeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            "id",
            "title",
            "description",
            "cooking_time_mins",
            "difficulty",
            "servings",
        ]


class RecipeDetailSerializer(serializers.ModelSerializer):
    ingredients = RecipeIngredientDetailSerializer(
        source="recipe_ingredients",
        many=True,
        read_only=True,
    )
    steps = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = [
            "id",
            "title",
            "description",
            "instructions",
            "steps",
            "cooking_time_mins",
            "difficulty",
            "servings",
            "ingredients",
        ]

    def get_steps(self, obj):
        return [line.strip() for line in obj.instructions.splitlines() if line.strip()]
