import { useCallback, useEffect, useState } from "react";
import {
  checkHealth,
  fetchIngredients,
  fetchRecipeDetail,
  fetchRecommendations,
} from "./api/client";
import Alert from "./components/ui/Alert";
import Badge from "./components/ui/Badge";
import Button from "./components/ui/Button";
import Navbar from "./components/ui/Navbar";
import PantryInput from "./components/PantryInput";
import FilterBar from "./components/FilterBar";
import RecipeCard from "./components/RecipeCard";
import RecipeModal from "./components/RecipeModal";

const STORAGE_KEY = "smart_pantry_items";

function loadInitialPantry() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export default function App() {
  const [pantryItems, setPantryItems] = useState(loadInitialPantry);
  const [knownIngredients, setKnownIngredients] = useState([]);
  const [ingredientsLoading, setIngredientsLoading] = useState(true);
  const [filters, setFilters] = useState({ search: "", difficulty: "", maxTime: "" });

  const [recommendations, setRecommendations] = useState([]);
  const [unmatchedInputs, setUnmatchedInputs] = useState([]);
  const [hasSearched, setHasSearched] = useState(false);

  const [aiMode, setAiMode] = useState("checking");
  const [recipeCount, setRecipeCount] = useState(24);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [selectedRecipe, setSelectedRecipe] = useState(null);
  const [modalLoading, setModalLoading] = useState(false);
  const [modalError, setModalError] = useState("");
  const [lastRecipeId, setLastRecipeId] = useState(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(pantryItems));
    } catch {
      // ignore storage quota errors
    }
  }, [pantryItems]);

  useEffect(() => {
    checkHealth()
      .then((data) => {
        setAiMode(data.ai_mode || "fallback");
        if (data.recipe_count) setRecipeCount(data.recipe_count);
      })
      .catch(() => setAiMode("offline"));

    setIngredientsLoading(true);
    fetchIngredients()
      .then((data) => setKnownIngredients(data.ingredients || []))
      .catch(() => setKnownIngredients([]))
      .finally(() => setIngredientsLoading(false));
  }, []);

  const runRecommendationSearch = useCallback(
    async (itemsToUse, filtersToUse) => {
      if (itemsToUse.length === 0) {
        setRecommendations([]);
        setUnmatchedInputs([]);
        return;
      }

      setLoading(true);
      setError("");
      try {
        const data = await fetchRecommendations(itemsToUse, filtersToUse);
        setRecommendations(data.recommendations || []);
        setUnmatchedInputs(data.unmatched_inputs || []);
        if (data.ai_mode) setAiMode(data.ai_mode);
      } catch (err) {
        setError(err.message || "Could not reach backend server.");
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    if (!hasSearched) return;
    const timer = setTimeout(() => {
      runRecommendationSearch(pantryItems, filters);
    }, 200);
    return () => clearTimeout(timer);
  }, [hasSearched, pantryItems, filters, runRecommendationSearch]);

  const handleAddIngredient = (rawName) => {
    const clean = rawName.trim();
    if (!clean) return;
    setPantryItems((prev) => {
      if (prev.some((item) => item.name.toLowerCase() === clean.toLowerCase())) {
        return prev;
      }
      return [...prev, { name: clean, is_leftover: false }];
    });
  };

  const handleRemoveIngredient = (nameToRemove) => {
    setPantryItems((prev) => prev.filter((item) => item.name !== nameToRemove));
  };

  const handleToggleLeftover = (nameToToggle) => {
    setPantryItems((prev) =>
      prev.map((item) =>
        item.name === nameToToggle
          ? { ...item, is_leftover: !item.is_leftover }
          : item
      )
    );
  };

  const handleLoadSample = (sampleList) => {
    setPantryItems(sampleList);
    setHasSearched(true);
  };

  const handleClearAll = () => {
    setPantryItems([]);
    setRecommendations([]);
    setUnmatchedInputs([]);
    setError("");
    setHasSearched(false);
  };

  const handleFindRecipes = () => {
    setHasSearched(true);
    runRecommendationSearch(pantryItems, filters);
  };

  const handleChangeFilter = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const handleResetFilters = () => {
    setFilters({ search: "", difficulty: "", maxTime: "" });
  };

  const handleViewRecipe = async (recipeId) => {
    setLastRecipeId(recipeId);
    setModalLoading(true);
    setModalError("");
    setSelectedRecipe(null);
    try {
      const detail = await fetchRecipeDetail(recipeId);
      setSelectedRecipe(detail);
    } catch (err) {
      setModalError(err.message || "Failed to load recipe details.");
    } finally {
      setModalLoading(false);
    }
  };

  const closeModal = () => {
    setSelectedRecipe(null);
    setModalLoading(false);
    setModalError("");
  };

  return (
    <div className="sp-app">
      <a href="#main-content" className="sp-skip-link">
        Skip to recipe recommendations
      </a>

      <Navbar aiMode={aiMode} recipeCount={recipeCount} />

      <div className="sp-workspace">
        <aside className="sp-pantry-column" aria-label="Pantry controls">
          <PantryInput
            pantryItems={pantryItems}
            knownIngredients={knownIngredients}
            ingredientsLoading={ingredientsLoading}
            onAddIngredient={handleAddIngredient}
            onRemoveIngredient={handleRemoveIngredient}
            onToggleLeftover={handleToggleLeftover}
            onLoadSample={handleLoadSample}
            onClearAll={handleClearAll}
            onFindRecipes={handleFindRecipes}
            loading={loading}
          />
        </aside>

        <main id="main-content" className="sp-results-column">
          <FilterBar
            filters={filters}
            onChangeFilter={handleChangeFilter}
            onResetFilters={handleResetFilters}
          />

          {error && (
            <Alert
              variant="error"
              role="alert"
              action={
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => runRecommendationSearch(pantryItems, filters)}
                >
                  Retry
                </Button>
              }
            >
              {error}
            </Alert>
          )}

          {unmatchedInputs.length > 0 && (
            <Alert variant="warning">
              Could not match safely:{" "}
              <strong>{unmatchedInputs.join(", ")}</strong>. Try another common
              ingredient name.
            </Alert>
          )}

          <section aria-labelledby="results-heading">
            <div className="sp-results-header">
              <div>
                <div className="sp-section-eyebrow">Step 2 · Curated Matches</div>
                <h2 id="results-heading">Recommended Recipes</h2>
              </div>

              <div aria-live="polite">
                {hasSearched && !loading && (
                  <Badge variant="sage">
                    {recommendations.length} recipe
                    {recommendations.length === 1 ? "" : "s"} found
                  </Badge>
                )}
              </div>
            </div>

            {!hasSearched ? (
              <div className="sp-state-box">
                <h3>Start with what is in your kitchen</h3>
                <p>
                  Add ingredients in the <strong>Your Pantry</strong> panel—or click{" "}
                  <strong>Load Sample Pantry</strong>—then press{" "}
                  <strong>Find Recipes</strong> to see ranked dishes.
                </p>
              </div>
            ) : loading ? (
              <div className="sp-skeleton-grid" aria-live="polite" aria-label="Loading recipes">
                <div className="sp-skeleton-card" />
                <div className="sp-skeleton-card" />
              </div>
            ) : recommendations.length === 0 ? (
              <div className="sp-state-box">
                <h3>No matching recipes found</h3>
                <p>
                  No dishes matched your current pantry items and active filters.
                  Try resetting filters or adding everyday staples like onion,
                  tomato, or oil.
                </p>
              </div>
            ) : (
              <div className="sp-recipe-grid">
                {recommendations.map((recipe) => (
                  <RecipeCard
                    key={recipe.id}
                    recipe={recipe}
                    onViewRecipe={handleViewRecipe}
                  />
                ))}
              </div>
            )}
          </section>
        </main>
      </div>

      <RecipeModal
        recipe={selectedRecipe}
        loading={modalLoading}
        error={modalError}
        onRetry={lastRecipeId ? () => handleViewRecipe(lastRecipeId) : undefined}
        onClose={closeModal}
      />
    </div>
  );
}
