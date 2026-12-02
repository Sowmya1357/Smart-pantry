from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from recipes.models import Ingredient, IngredientSynonym, Recipe, RecipeIngredient
from recipes.services import matcher
from recipes.services.recommender import recommend_recipes


class _FakeScores:
    """Minimal array-like helper so AI matcher unit tests work without requiring numpy."""

    def __init__(self, values):
        self.values = values

    def argsort(self):
        return sorted(range(len(self.values)), key=lambda i: self.values[i])

    def __getitem__(self, item):
        if isinstance(item, slice):
            return _FakeScores(self.values[item])
        return self.values[item]


class _FakeMatrix:
    def __init__(self, rows):
        self.rows = rows

    def __matmul__(self, vec):
        scores = [sum(a * b for a, b in zip(row, vec)) for row in self.rows]
        return _FakeScores(scores)


class _FakeSentenceTransformer:
    """Deterministic stub embedder for fast unit testing of Tier 3 + guardrails."""

    VECTORS = {
        "bell pepper": [1.0, 0.0, 0.0],
        "potato": [0.0, 1.0, 0.0],
        "tomato": [0.0, 0.0, 1.0],
        "yellow bell pepper": [0.92, 0.0, 0.0],
        "sweet potato": [0.0, 0.95, 0.0],
    }

    def encode(self, texts, normalize_embeddings=True, show_progress_bar=False):
        return [self.VECTORS.get(t, [0.1, 0.1, 0.1]) for t in texts]


@override_settings(ENABLE_AI_MATCHING=False)
class MatcherUnitTests(TestCase):
    def setUp(self):
        matcher.reset_ai_cache()
        self.bell_pepper = Ingredient.objects.create(name="bell pepper", category="vegetable")
        self.tomato = Ingredient.objects.create(name="tomato", category="vegetable")
        self.potato = Ingredient.objects.create(name="potato", category="vegetable")
        self.oats = Ingredient.objects.create(name="oats", category="grain")

        IngredientSynonym.objects.create(ingredient=self.bell_pepper, alias="capsicum")

    def test_tier1_exact_and_plural_normalization(self):
        resolved, matched, unmatched = matcher.resolve_ingredients(
            [
                {"name": "  Tomatoes! ", "is_leftover": False},
                {"name": "Oats", "is_leftover": True},
            ]
        )
        self.assertEqual(unmatched, [])
        self.assertEqual(len(resolved), 2)
        self.assertEqual(resolved[self.tomato.id]["match_type"], "exact")
        self.assertTrue(resolved[self.oats.id]["is_leftover"])
        self.assertEqual(matched[0]["matched_to"], "tomato")

    def test_tier2_synonym_resolution_and_duplicate_leftover_merge(self):
        resolved, matched, unmatched = matcher.resolve_ingredients(
            [
                {"name": "Capsicum", "is_leftover": False},
                {"name": "bell pepper", "is_leftover": True},
            ]
        )
        self.assertEqual(unmatched, [])
        self.assertEqual(len(resolved), 1)
        self.assertTrue(resolved[self.bell_pepper.id]["is_leftover"])
        self.assertEqual(matched[0]["match_type"], "synonym")
        self.assertEqual(matched[0]["matched_to"], "bell pepper")

    def test_guardrails_block_unsafe_substitutions(self):
        self.assertFalse(matcher.passes_ai_guardrails("sweet potato", "potato"))
        self.assertFalse(matcher.passes_ai_guardrails("garlic", "garlic powder"))
        self.assertFalse(matcher.passes_ai_guardrails("coconut", "coconut milk"))
        self.assertTrue(matcher.passes_ai_guardrails("yellow bell pepper", "bell pepper"))

    @override_settings(ENABLE_AI_MATCHING=True)
    def test_tier3_ai_matching_with_guardrails(self):
        matcher.reset_ai_cache()
        fake_model = _FakeSentenceTransformer()
        canonical_names = sorted(["bell pepper", "potato", "tomato", "oats"])
        fake_matrix = _FakeMatrix(fake_model.encode(canonical_names))

        with patch.object(matcher._ai_state, "ensure_loaded", return_value=True):
            matcher._ai_state.available = True
            matcher._ai_state.model = fake_model
            matcher._ai_state.canonical_names = canonical_names
            matcher._ai_state.canonical_embeddings = fake_matrix

            resolved, matched, unmatched = matcher.resolve_ingredients(
                [
                    {"name": "yellow bell pepper", "is_leftover": False},
                    {"name": "sweet potato", "is_leftover": False},
                ]
            )

        self.assertIn(self.bell_pepper.id, resolved)
        self.assertEqual(resolved[self.bell_pepper.id]["match_type"], "ai")
        # 'sweet potato' has high vector similarity to 'potato' but must be blocked by guardrail
        self.assertNotIn(self.potato.id, resolved)
        self.assertEqual(unmatched, ["sweet potato"])

    def test_fallback_mode_when_ai_disabled(self):
        self.assertEqual(matcher.get_ai_mode(), "fallback")


@override_settings(ENABLE_AI_MATCHING=False)
class RecommenderUnitTests(TestCase):
    def setUp(self):
        matcher.reset_ai_cache()
        self.rice = Ingredient.objects.create(name="cooked rice", category="grain")
        self.egg = Ingredient.objects.create(name="egg", category="protein")
        self.onion = Ingredient.objects.create(name="onion", category="vegetable")
        self.soy = Ingredient.objects.create(name="soy sauce", category="pantry")
        self.cilantro = Ingredient.objects.create(name="cilantro", category="vegetable")

        self.recipe_rice = Recipe.objects.create(
            title="Egg Fried Rice",
            description="Quick fried rice",
            instructions="1. Fry\n2. Serve",
            cooking_time_mins=15,
            difficulty="Easy",
            servings=2,
        )
        RecipeIngredient.objects.create(recipe=self.recipe_rice, ingredient=self.rice, quantity="2 cups", is_optional=False)
        RecipeIngredient.objects.create(recipe=self.recipe_rice, ingredient=self.egg, quantity="2", is_optional=False)
        RecipeIngredient.objects.create(recipe=self.recipe_rice, ingredient=self.cilantro, quantity="1 tbsp", is_optional=True)

        self.recipe_omelette = Recipe.objects.create(
            title="Onion Omelette",
            description="Simple omelette",
            instructions="1. Beat\n2. Cook",
            cooking_time_mins=10,
            difficulty="Easy",
            servings=1,
        )
        RecipeIngredient.objects.create(recipe=self.recipe_omelette, ingredient=self.egg, quantity="2", is_optional=False)
        RecipeIngredient.objects.create(recipe=self.recipe_omelette, ingredient=self.onion, quantity="1", is_optional=False)

    def test_leftover_boost_ranks_leftover_recipe_first(self):
        # Both recipes have 100% required coverage; cooked rice is marked leftover so Egg Fried Rice must win
        result = recommend_recipes(
            [
                {"name": "cooked rice", "is_leftover": True},
                {"name": "egg", "is_leftover": False},
                {"name": "onion", "is_leftover": False},
            ]
        )
        titles = [item["title"] for item in result["recommendations"]]
        self.assertEqual(titles[0], "Egg Fried Rice")
        self.assertEqual(result["recommendations"][0]["coverage_percent"], 100.0)
        self.assertIn("Uses 1 leftover item", result["recommendations"][0]["explanation"])

    def test_missing_optional_ingredient_does_not_reduce_coverage(self):
        result = recommend_recipes(
            [
                {"name": "cooked rice", "is_leftover": False},
                {"name": "egg", "is_leftover": False},
            ]
        )
        egg_rice = result["recommendations"][0]
        self.assertEqual(egg_rice["title"], "Egg Fried Rice")
        self.assertEqual(egg_rice["coverage_percent"], 100.0)
        self.assertEqual(len(egg_rice["missing_ingredients"]), 0)
        self.assertEqual(egg_rice["optional_ingredients"][0]["name"], "cilantro")
        self.assertFalse(egg_rice["optional_ingredients"][0]["available"])

    def test_empty_pantry_returns_empty_recommendations(self):
        result = recommend_recipes([])
        self.assertEqual(result["recommendations"], [])


@override_settings(ENABLE_AI_MATCHING=False)
class RecipeAPITests(APITestCase):
    def setUp(self):
        matcher.reset_ai_cache()
        self.pepper = Ingredient.objects.create(name="bell pepper", category="vegetable")
        self.rice = Ingredient.objects.create(name="cooked rice", category="grain")
        IngredientSynonym.objects.create(ingredient=self.pepper, alias="capsicum")

        self.recipe = Recipe.objects.create(
            title="Pepper Rice",
            description="Easy pepper rice",
            instructions="1. Heat pan\n2. Toss rice and pepper",
            cooking_time_mins=15,
            difficulty="Easy",
            servings=2,
        )
        RecipeIngredient.objects.create(recipe=self.recipe, ingredient=self.pepper, quantity="1", is_optional=False)
        RecipeIngredient.objects.create(recipe=self.recipe, ingredient=self.rice, quantity="2 cups", is_optional=False)

    def test_health_endpoint(self):
        res = self.client.get("/api/health/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "ok")
        self.assertEqual(res.data["ai_mode"], "fallback")
        self.assertEqual(res.data["recipe_count"], 1)

    def test_ingredients_autocomplete_includes_synonym_target(self):
        res = self.client.get("/api/ingredients/?q=cap")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["ingredients"], ["bell pepper"])

    def test_recommendations_endpoint_valid_and_filtered(self):
        res = self.client.post(
            "/api/recommendations/",
            data={
                "ingredients": [
                    {"name": "capsicum", "is_leftover": False},
                    {"name": "cooked rice", "is_leftover": True},
                ],
                "filters": {"difficulty": "Easy", "max_time": 20},
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data["recommendations"]), 1)
        rec = res.data["recommendations"][0]
        self.assertEqual(rec["coverage_percent"], 100.0)
        self.assertEqual(rec["leftovers_used"], ["cooked rice"])

    def test_recommendations_endpoint_invalid_payload_returns_400(self):
        res = self.client.post(
            "/api/recommendations/",
            data={"ingredients": "invalid"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_recipe_detail_endpoint_and_404(self):
        res = self.client.get(f"/api/recipes/{self.recipe.id}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data["steps"]), 2)

        missing = self.client.get("/api/recipes/9999/")
        self.assertEqual(missing.status_code, status.HTTP_404_NOT_FOUND)
