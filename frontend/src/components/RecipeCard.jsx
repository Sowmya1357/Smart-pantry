import { getRecipeVisual } from "../utils/recipeImages";
import Button from "./ui/Button";
import { Card } from "./ui/Card";
import {
  ArrowRightIcon,
  BookmarkStarIcon,
  ClockIcon,
  UsersIcon,
} from "./ui/Icons";

export default function RecipeCard({ recipe, onViewRecipe }) {
  const visual = getRecipeVisual(recipe.title);
  const matchTier =
    recipe.coverage_percent >= 75
      ? "high"
      : recipe.coverage_percent >= 45
      ? "mid"
      : "low";

  return (
    <Card as="article" className="sp-recipe-card">
      <div style={{ display: "flex", flexDirection: "column", flex: 1 }}>
        <div className="sp-recipe-media">
          <img src={visual.src} alt={recipe.title} />
          <span className="sp-media-tag">{visual.label}</span>
          <span className={`sp-match-pill sp-match-pill--${matchTier}`}>
            {recipe.coverage_percent}% Match
          </span>
          {recipe.leftovers_used.length > 0 && (
            <span className="sp-leftover-ribbon">
              <BookmarkStarIcon size={12} filled />
              Uses Leftover
            </span>
          )}
        </div>

        <div className="sp-recipe-body">
          <h3 className="sp-recipe-title">{recipe.title}</h3>

          <div className="sp-recipe-meta">
            <span className="sp-meta-item">
              <ClockIcon size={14} />
              {recipe.cooking_time_mins} mins
            </span>
            <span>·</span>
            <span>{recipe.difficulty}</span>
            <span>·</span>
            <span className="sp-meta-item">
              <UsersIcon size={14} />
              Serves {recipe.servings}
            </span>
          </div>

          <div className="sp-explanation">{recipe.explanation}</div>

          {recipe.description && (
            <p className="sp-recipe-desc">{recipe.description}</p>
          )}

          <div className="sp-ing-section">
            <span className="sp-ing-heading">
              Available ({recipe.available_ingredients.length})
            </span>
            <div className="sp-chip-row">
              {recipe.available_ingredients.map((item) => {
                const showMapped =
                  item.matched_from &&
                  item.matched_from.trim().toLowerCase() !== item.name.toLowerCase();
                const mappingNote = showMapped
                  ? ` (via ${item.matched_from}${item.match_type === "ai" ? " · AI" : ""})`
                  : "";
                return (
                  <span
                    key={item.name}
                    className={`sp-chip ${
                      item.is_leftover ? "sp-chip--leftover" : "sp-chip--available"
                    }`}
                  >
                    {item.is_leftover ? "★ " : ""}
                    {item.name}
                    {mappingNote}
                  </span>
                );
              })}
            </div>
          </div>

          <div className="sp-ing-section">
            <span className="sp-ing-heading">
              Missing Required ({recipe.missing_ingredients.length})
            </span>
            <div className="sp-chip-row">
              {recipe.missing_ingredients.length === 0 ? (
                <span className="sp-chip sp-chip--available">
                  All required items on hand
                </span>
              ) : (
                recipe.missing_ingredients.map((item) => (
                  <span key={item.name} className="sp-chip sp-chip--missing">
                    + {item.name}
                  </span>
                ))
              )}
            </div>
          </div>

          {recipe.optional_ingredients.length > 0 && (
            <div className="sp-ing-section">
              <span className="sp-ing-heading">
                Optional ({recipe.optional_ingredients.length})
              </span>
              <div className="sp-chip-row">
                {recipe.optional_ingredients.map((item) => (
                  <span key={item.name} className="sp-chip sp-chip--optional">
                    {item.available ? "✓ " : ""}
                    {item.name}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="sp-recipe-footer">
        <Button
          variant="primary"
          fullWidth
          onClick={() => onViewRecipe(recipe.id)}
        >
          View Recipe &amp; Steps
          <ArrowRightIcon size={15} />
        </Button>
      </div>
    </Card>
  );
}
