# Smart Pantry: AI-Based Ingredient Recommendation & Food Waste Reduction System

A Proof of Concept (POC) web application built for the **PiOne Technologies** Project-Based Assessment. Smart Pantry recommends practical recipes from ingredients users already have at home, prioritizes **leftover / use-soon** items to reduce food waste, separates **available**, **missing**, and **optional** ingredients, and enhances ingredient matching with a lightweight Hugging Face model (`all-MiniLM-L6-v2`) backed by a deterministic Python fallback.

---

## Key Features
- **Ingredient Management & Persistence:** Autocomplete input, one-click sample pantry loader, add/remove chips, and `localStorage` persistence.
- **Leftover / Use-Soon Prioritization:** Mark any ingredient as a leftover to boost recipes that use it before it spoils.
- **Transparent Ranking & Explainability:** Every recipe displays a coverage match %, score-ordered placement, and a *"Why recommended"* explanation banner.
- **Clear Ingredient Breakdown:** Visually separates **Available**, **Missing (Required)**, and **Optional** ingredients.
- **Safe 3-Tier Ingredient Matching:**
  1. **Tier 1:** Exact & normalized text match (e.g., `Tomatoes!` → `tomato`)
  2. **Tier 2:** Controlled culinary synonym lookup (e.g., `capsicum` → `bell pepper`, `boiled rice` → `cooked rice`, `curd` → `yogurt`)
  3. **Tier 3:** Hugging Face `all-MiniLM-L6-v2` semantic similarity (`>= 0.78`) with culinary safety guardrails and automatic fallback mode if unavailable
- **Search, Filters & Cooking Steps:** Filter by keyword, difficulty (`Easy`, `Medium`, `Hard`), and max cooking time, and open step-by-step recipe instructions in a modal.

---

## Tech Stack
- **Frontend:** React (Vite), HTML5, CSS3, JavaScript
- **Backend:** Python, Django, Django REST Framework, `django-cors-headers`
- **Database:** SQLite (`db.sqlite3`)
- **AI / NLP:** Hugging Face `sentence-transformers/all-MiniLM-L6-v2` (CPU-friendly enhancement with Python fallback)
- **Testing & Tools:** Django `TestCase` / `APITestCase`, Postman, Git / GitHub

---

## Project Documentation
- [PROJECT_PLAN.md](./PROJECT_PLAN.md) — Full project planning and Agile breakdown
- [PRD.md](./PRD.md) — Product Requirements Document (POC scope & user stories)
- [TAD.md](./TAD.md) — Technical Architecture Document (API contracts, schema, algorithm)
- [WBS.md](./WBS.md) — Work Breakdown Structure
- [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md) — System context, component & sequence diagrams
- [docs/test_cases.md](./docs/test_cases.md) — Automated and manual test cases
- [docs/PROJECT_REPORT.md](./docs/PROJECT_REPORT.md) — Structured 5-page assessment report draft
- [docs/DEMO_VIDEO_SCRIPT.md](./docs/DEMO_VIDEO_SCRIPT.md) — 3–5 minute demo walkthrough script

---

## Repository Structure

```text
smart-pantry/
├── PROJECT_PLAN.md
├── PRD.md
├── TAD.md
├── WBS.md
├── SYSTEM_ARCHITECTURE.md
├── README.md
├── docs/
│   ├── DEMO_VIDEO_SCRIPT.md
│   ├── PROJECT_REPORT.md
│   └── test_cases.md
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── smart_pantry/
│   └── recipes/
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       ├── tests.py
│       ├── management/commands/seed_data.py
│       └── services/
│           ├── matcher.py
│           └── recommender.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── index.css
        ├── api/client.js
        └── components/
            ├── PantryInput.jsx
            ├── FilterBar.jsx
            ├── RecipeCard.jsx
            └── RecipeModal.jsx
```

---

## Local Setup & Running the App

### 1. Backend (Django + DRF)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
Backend runs at: `http://127.0.0.1:8000` (Health check: `http://127.0.0.1:8000/api/health/`).

> **Note:** On the first AI health/recommendation request, `sentence-transformers` downloads `all-MiniLM-L6-v2` (~80 MB) once and caches it locally. If offline or unavailable, the backend automatically switches to `fallback` mode (`Exact + Synonym`).

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at: `http://localhost:5173`.

### 3. Run Automated Backend Tests
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py test
```

---

## API Endpoints Summary

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health/` | Service health, AI mode (`active` or `fallback`), and catalog counts |
| `GET` | `/api/ingredients/?q=` | Autocomplete list of canonical ingredients (also matches synonyms) |
| `POST` | `/api/recommendations/` | Matches pantry items, ranks recipes, and explains results |
| `GET` | `/api/recipes/` | Browse and filter all recipes (`?q=`, `?difficulty=`, `?max_time=`) |
| `GET` | `/api/recipes/<id>/` | Full recipe detail with ingredient quantities and cooking steps |
