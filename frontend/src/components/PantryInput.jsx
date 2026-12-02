import { useMemo, useState } from "react";
import Button from "./ui/Button";
import { Card, CardBody, CardFooter, CardHeader } from "./ui/Card";
import { BookmarkStarIcon, CheckIcon, CloseIcon, PlusIcon } from "./ui/Icons";

const SAMPLE_PANTRY = [
  { name: "cooked rice", is_leftover: true },
  { name: "capsicum", is_leftover: false },
  { name: "onion", is_leftover: false },
  { name: "egg", is_leftover: false },
  { name: "garlic", is_leftover: false },
];

const QUICK_PICKS = [
  "tomato",
  "onion",
  "cooked rice",
  "capsicum",
  "egg",
  "garlic",
  "paneer",
  "spinach",
  "bread",
  "potato",
];

export default function PantryInput({
  pantryItems,
  knownIngredients,
  ingredientsLoading,
  onAddIngredient,
  onRemoveIngredient,
  onToggleLeftover,
  onLoadSample,
  onClearAll,
  onFindRecipes,
  loading,
}) {
  const [inputValue, setInputValue] = useState("");
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [activeIdx, setActiveIdx] = useState(-1);

  const existingSet = useMemo(
    () => new Set(pantryItems.map((item) => item.name.toLowerCase())),
    [pantryItems]
  );

  const suggestions = useMemo(() => {
    const q = inputValue.trim().toLowerCase();
    if (!q) return [];
    return knownIngredients
      .filter((name) => name.includes(q) && !existingSet.has(name))
      .slice(0, 7);
  }, [inputValue, knownIngredients, existingSet]);

  const isDropdownOpen = showSuggestions && suggestions.length > 0;

  const submitIngredient = (nameToAdd) => {
    const trimmed = nameToAdd.trim();
    if (!trimmed) return;
    onAddIngredient(trimmed);
    setInputValue("");
    setShowSuggestions(false);
    setActiveIdx(-1);
  };

  const handleKeyDown = (e) => {
    if (e.key === "ArrowDown" && isDropdownOpen) {
      e.preventDefault();
      setActiveIdx((prev) => (prev + 1) % suggestions.length);
    } else if (e.key === "ArrowUp" && isDropdownOpen) {
      e.preventDefault();
      setActiveIdx((prev) => (prev <= 0 ? suggestions.length - 1 : prev - 1));
    } else if (e.key === "Escape") {
      setShowSuggestions(false);
      setActiveIdx(-1);
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (isDropdownOpen && activeIdx >= 0 && suggestions[activeIdx]) {
        submitIngredient(suggestions[activeIdx]);
      } else {
        submitIngredient(inputValue);
      }
    }
  };

  return (
    <Card as="section" className="sp-pantry-card" aria-labelledby="pantry-heading">
      <CardHeader>
        <div className="sp-section-eyebrow">Step 1 · Kitchen Inventory</div>
        <div className="sp-pantry-title-row">
          <div>
            <h2 id="pantry-heading">Your Pantry</h2>
            <p className="sp-pantry-subtitle">
              List ingredients on hand and mark leftovers to prioritize them.
            </p>
          </div>
        </div>

        <div className="sp-pantry-actions">
          <Button
            variant="accent"
            size="sm"
            onClick={() => onLoadSample(SAMPLE_PANTRY)}
          >
            Load Sample Pantry
          </Button>
          {pantryItems.length > 0 && (
            <Button variant="secondary" size="sm" onClick={onClearAll}>
              Clear All
            </Button>
          )}
        </div>
      </CardHeader>

      <CardBody>
        <label htmlFor="pantry-ingredient-input" className="sp-field-label">
          Add an ingredient
        </label>
        <div className="sp-input-group">
          <div className="sp-autocomplete">
            <input
              id="pantry-ingredient-input"
              className="sp-input"
              type="text"
              role="combobox"
              aria-autocomplete="list"
              aria-expanded={isDropdownOpen}
              aria-controls="pantry-suggestions"
              aria-activedescendant={
                isDropdownOpen && activeIdx >= 0
                  ? `pantry-suggestion-${activeIdx}`
                  : undefined
              }
              placeholder={
                ingredientsLoading
                  ? "Loading ingredients..."
                  : "e.g., tomato, capsicum, rice"
              }
              value={inputValue}
              onChange={(e) => {
                setInputValue(e.target.value);
                setShowSuggestions(true);
                setActiveIdx(-1);
              }}
              onFocus={() => setShowSuggestions(true)}
              onBlur={() => setTimeout(() => setShowSuggestions(false), 150)}
              onKeyDown={handleKeyDown}
            />

            {isDropdownOpen && (
              <ul
                id="pantry-suggestions"
                className="sp-suggestions"
                role="listbox"
              >
                {suggestions.map((item, idx) => (
                  <li
                    key={item}
                    id={`pantry-suggestion-${idx}`}
                    role="option"
                    aria-selected={idx === activeIdx}
                    className={`sp-suggestions__item ${idx === activeIdx ? "is-active" : ""}`}
                    onMouseDown={() => submitIngredient(item)}
                  >
                    {item}
                  </li>
                ))}
              </ul>
            )}
          </div>

          <Button
            variant="secondary"
            onClick={() => submitIngredient(inputValue)}
            aria-label="Add ingredient to pantry"
          >
            <PlusIcon size={15} />
            Add
          </Button>
        </div>

        <div className="sp-staples">
          <span className="sp-field-label">Common staples</span>
          <div className="sp-staples__list">
            {QUICK_PICKS.map((name) => {
              const added = existingSet.has(name);
              return (
                <button
                  key={name}
                  type="button"
                  disabled={added}
                  className={`sp-staple-btn ${added ? "is-added" : ""}`}
                  onClick={() => onAddIngredient(name)}
                >
                  {added && <CheckIcon size={12} />}
                  <span>{name}</span>
                </button>
              );
            })}
          </div>
        </div>

        {pantryItems.length > 0 ? (
          <div className="sp-pantry-list" aria-label="Selected pantry ingredients">
            {pantryItems.map((item) => (
              <div
                key={item.name}
                className={`sp-pantry-item ${item.is_leftover ? "is-leftover" : ""}`}
              >
                <span className="sp-pantry-item__name">{item.name}</span>
                <div className="sp-pantry-item__controls">
                  <button
                    type="button"
                    aria-pressed={item.is_leftover}
                    className={`sp-leftover-btn ${item.is_leftover ? "is-active" : ""}`}
                    onClick={() => onToggleLeftover(item.name)}
                    title="Prioritize recipes that use this leftover ingredient"
                  >
                    <BookmarkStarIcon size={12} filled={item.is_leftover} />
                    {item.is_leftover ? "Leftover" : "Mark leftover"}
                  </button>
                  <button
                    type="button"
                    className="sp-icon-btn"
                    onClick={() => onRemoveIngredient(item.name)}
                    aria-label={`Remove ${item.name}`}
                  >
                    <CloseIcon size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="sp-pantry-empty">
            Your pantry list is empty. Add ingredients above or load the sample pantry.
          </div>
        )}
      </CardBody>

      <CardFooter>
        <p className="sp-pantry-note">
          Items marked <strong>Leftover</strong> receive priority ranking (+12 pts) to help reduce kitchen waste.
        </p>
        <Button
          variant="primary"
          size="lg"
          fullWidth
          disabled={pantryItems.length === 0 || loading}
          onClick={onFindRecipes}
        >
          {loading ? "Finding Recipes..." : "Find Recipes"}
        </Button>
      </CardFooter>
    </Card>
  );
}
