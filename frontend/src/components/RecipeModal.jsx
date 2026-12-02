import { getRecipeVisual } from "../utils/recipeImages";
import Alert from "./ui/Alert";
import Badge from "./ui/Badge";
import Button from "./ui/Button";
import { ClockIcon, CloseIcon, UsersIcon } from "./ui/Icons";
import Modal from "./ui/Modal";

export default function RecipeModal({
  recipe,
  loading,
  error,
  onRetry,
  onClose,
}) {
  const isOpen = Boolean(recipe || loading || error);
  const visual = recipe ? getRecipeVisual(recipe.title) : null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} titleId="recipe-modal-title">
      {loading && (
        <div className="sp-modal-body" style={{ textAlign: "center", padding: "3rem 1.5rem" }}>
          <h2 id="recipe-modal-title" style={{ marginBottom: "0.5rem" }}>
            Loading Recipe...
          </h2>
          <p className="sp-recipe-desc">Fetching ingredient quantities and cooking steps.</p>
        </div>
      )}

      {!loading && error && (
        <div className="sp-modal-body">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
            <h2 id="recipe-modal-title">Unable to Load Recipe</h2>
            <Button variant="ghost" size="sm" onClick={onClose} aria-label="Close modal">
              <CloseIcon size={16} />
            </Button>
          </div>
          <Alert
            variant="error"
            role="alert"
            action={
              onRetry && (
                <Button variant="secondary" size="sm" onClick={onRetry}>
                  Retry
                </Button>
              )
            }
          >
            {error}
          </Alert>
        </div>
      )}

      {!loading && !error && recipe && (
        <>
          <div className="sp-modal-hero">
            <img src={visual.src} alt={recipe.title} />
            <button
              type="button"
              className="sp-modal-close"
              onClick={onClose}
              aria-label="Close recipe dialog"
            >
              <CloseIcon size={17} />
            </button>
            <div className="sp-modal-hero__scrim">
              <div>
                <Badge variant="neutral">{visual.label}</Badge>
              </div>
              <h2 id="recipe-modal-title">{recipe.title}</h2>
            </div>
          </div>

          <div className="sp-modal-body">
            <div className="sp-recipe-meta" style={{ marginBottom: "0.9rem" }}>
              <span className="sp-meta-item">
                <ClockIcon size={14} />
                {recipe.cooking_time_mins} mins
              </span>
              <span>·</span>
              <Badge
                variant={
                  recipe.difficulty === "Easy"
                    ? "sage"
                    : recipe.difficulty === "Medium"
                    ? "amber"
                    : "rust"
                }
              >
                {recipe.difficulty}
              </Badge>
              <span>·</span>
              <span className="sp-meta-item">
                <UsersIcon size={14} />
                Serves {recipe.servings}
              </span>
            </div>

            {recipe.description && (
              <p className="sp-recipe-desc">{recipe.description}</p>
            )}

            <section className="sp-modal-section">
              <h3>Ingredients</h3>
              <ul className="sp-modal-ing-grid">
                {recipe.ingredients.map((ing) => (
                  <li key={ing.name} className="sp-modal-ing-row">
                    <strong>{ing.name}</strong>
                    <span>
                      {ing.quantity || "to taste"}
                      {ing.is_optional ? " (optional)" : ""}
                    </span>
                  </li>
                ))}
              </ul>
            </section>

            <section className="sp-modal-section">
              <h3>Method</h3>
              <ol className="sp-modal-steps">
                {recipe.steps.map((step, idx) => (
                  <li key={idx} className="sp-modal-step">
                    <span className="sp-step-index">{idx + 1}</span>
                    <p>{step.replace(/^\d+\.\s*/, "")}</p>
                  </li>
                ))}
              </ol>
            </section>
          </div>
        </>
      )}
    </Modal>
  );
}
