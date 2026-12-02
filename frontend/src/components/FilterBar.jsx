import Button from "./ui/Button";
import { Card, CardBody } from "./ui/Card";
import { SearchIcon } from "./ui/Icons";

export default function FilterBar({ filters, onChangeFilter, onResetFilters }) {
  const hasActiveFilters = Boolean(
    filters.search || filters.difficulty || filters.maxTime
  );

  return (
    <Card as="section" className="sp-filter-card" aria-label="Search and filter recipes">
      <CardBody>
        <div className="sp-filter-grid">
          <div>
            <label htmlFor="recipe-search-input" className="sp-field-label">
              Search dishes
            </label>
            <div className="sp-search-wrap">
              <span className="sp-search-wrap__icon">
                <SearchIcon size={15} />
              </span>
              <input
                id="recipe-search-input"
                className="sp-input"
                type="text"
                placeholder="Search by title or keyword..."
                value={filters.search}
                onChange={(e) => onChangeFilter("search", e.target.value)}
              />
            </div>
          </div>

          <div>
            <label htmlFor="difficulty-filter" className="sp-field-label">
              Difficulty
            </label>
            <select
              id="difficulty-filter"
              className="sp-select"
              value={filters.difficulty}
              onChange={(e) => onChangeFilter("difficulty", e.target.value)}
            >
              <option value="">All levels</option>
              <option value="Easy">Easy</option>
              <option value="Medium">Medium</option>
              <option value="Hard">Hard</option>
            </select>
          </div>

          <div>
            <label htmlFor="max-time-filter" className="sp-field-label">
              Max time
            </label>
            <select
              id="max-time-filter"
              className="sp-select"
              value={filters.maxTime}
              onChange={(e) => onChangeFilter("maxTime", e.target.value)}
            >
              <option value="">Any time</option>
              <option value="15">15 mins or less</option>
              <option value="20">20 mins or less</option>
              <option value="30">30 mins or less</option>
            </select>
          </div>
        </div>

        {hasActiveFilters && (
          <div style={{ marginTop: "0.75rem", textAlign: "right" }}>
            <Button variant="ghost" size="sm" onClick={onResetFilters}>
              Reset filters
            </Button>
          </div>
        )}
      </CardBody>
    </Card>
  );
}
