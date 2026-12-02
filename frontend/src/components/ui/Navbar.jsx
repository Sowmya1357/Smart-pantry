import Badge from "./Badge";
import { BookOpenIcon } from "./Icons";

export default function Navbar({ aiMode, recipeCount }) {
  const getStatusProps = () => {
    if (aiMode === "active") {
      return { variant: "sage", label: "Semantic AI Active" };
    }
    if (aiMode === "fallback") {
      return { variant: "amber", label: "Standard Matching Mode" };
    }
    if (aiMode === "offline") {
      return { variant: "rust", label: "Backend Offline" };
    }
    return { variant: "neutral", label: "Checking status..." };
  };

  const status = getStatusProps();

  return (
    <header className="sp-navbar">
      <div className="sp-navbar__inner">
        <div className="sp-navbar__brand">
          <span className="sp-brand-mark" aria-hidden="true">
            <BookOpenIcon size={18} />
          </span>
          <div>
            <div className="sp-navbar__eyebrow">Kitchen &amp; Leftover Guide</div>
            <h1 className="sp-navbar__title">Smart Pantry</h1>
          </div>
        </div>

        <p className="sp-navbar__tagline">
          Practical recipes ranked by what is already in your kitchen—with priority for leftovers.
        </p>

        <div className="sp-navbar__meta">
          <Badge variant="neutral">{recipeCount} Curated Recipes</Badge>
          <Badge variant={status.variant}>
            <span className={`sp-status-dot sp-status-dot--${status.variant}`} aria-hidden="true" />
            {status.label}
          </Badge>
        </div>
      </div>
    </header>
  );
}
