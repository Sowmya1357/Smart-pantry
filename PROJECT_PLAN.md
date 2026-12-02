# Smart Pantry: AI-Based Ingredient Recommendation and Food Waste Reduction System

**Project Type:** Proof of Concept (POC) — Internship Selection Assessment (PiOne Technologies)  
**Author:** Sowmya  
**Estimated Timeline:** 1–2 Weeks (5 Agile Iterations)

---

## 1. Refined Problem Statement

### The Real-World Problem
Every day, students, working professionals, and home cooks open their fridge or pantry with several ingredients on hand—including leftover items from earlier meals—yet struggle to decide what to cook. Because they are unsure which recipes fit their exact ingredients, they often either order takeout, buy duplicate groceries, or let leftover ingredients spoil and go to waste.

### Why Existing Solutions Fall Short
Most recipe websites work backwards: you pick a dish first, then shop for a long list of ingredients. Even basic ingredient-search tools often:
- Treat all ingredients equally without prioritizing leftovers or items that need to be used soon.
- Hide how many extra items you need to buy.
- Fail to handle everyday naming differences (e.g., *capsicum* vs. *bell pepper*, *chilli powder* vs. *red chili powder*).
- Act like black boxes without explaining *why* a recipe was recommended.

### Proposed Solution
**Smart Pantry** is a lightweight web application that takes the ingredients a user already has—including items marked as **leftovers / use soon**—and ranks practical recipes by how well they use those ingredients while minimizing extra shopping. It clearly separates **available**, **missing**, and **optional** ingredients and explains *why* each recipe was recommended.

---

## 2. Project Objectives

1. **Reduce Decision Fatigue & Food Waste:** Help users turn existing kitchen items and leftovers into practical meals.
2. **Transparent Ingredient Matching:** Clearly show match percentage along with available, missing, and optional ingredients for every recipe.
3. **Smart Prioritization:** Rank recipes higher when they cover more required ingredients, need fewer extra purchases, and use leftover/expiring items.
4. **Resilient AI Enhancement:** Use a lightweight Hugging Face language model (`all-MiniLM-L6-v2`) to handle ingredient name variations safely, while keeping the core Python ranking engine 100% functional even without AI.
5. **Deliver a Clean, Demo-Ready POC:** Build a focused, well-documented application within 1–2 weeks that can be easily demonstrated in 3–5 minutes.

---

## 3. Functional Requirements

| ID | Requirement | Description |
| :--- | :--- | :--- |
| **FR-1** | **Ingredient Input & Removal** | Users can type or select ingredients from autocomplete suggestions and add or remove them from their pantry list. |
| **FR-2** | **Leftover / Use-Soon Tagging** | Users can mark any added ingredient as "Leftover / Use Soon" so recipes using it receive higher ranking priority. |
| **FR-3** | **Recipe Recommendation & Ranking** | Users request recommendations and receive a ranked list of matching recipes sorted by relevance score. |
| **FR-4** | **Ingredient Breakdown** | Each recipe card clearly separates **Available**, **Missing (Required)**, and **Optional** ingredients. |
| **FR-5** | **Match Percentage & Explanation** | Each recipe displays a match percentage (e.g., `80%`) and a plain-English explanation (e.g., *"Uses 2 leftover items • Only 1 ingredient missing"*). |
| **FR-6** | **Recipe Details View** | Clicking a recipe opens step-by-step cooking instructions, cooking time, difficulty level, and servings. |
| **FR-7** | **Search & Filtering** | Users can filter recommendations by maximum cooking time, difficulty (`Easy`, `Medium`, `Hard`), or search by recipe name. |
| **FR-8** | **Synonym & Semantic Matching** | System recognizes common ingredient equivalents (e.g., *capsicum* ↔ *bell pepper*) and shows when an ingredient was matched via synonym or AI. |

---

## 4. Non-Functional Requirements

| Category | Requirement |
| :--- | :--- |
| **Usability** | Clean, uncluttered interface; users should be able to add ingredients and see recipes in under 30 seconds without creating an account. |
| **Performance** | Recommendation API should respond in under 1 second by precomputing AI ingredient vectors once at server startup instead of on every request. |
| **Reliability (Fallback)** | If the Hugging Face model fails to load or is disabled, the Python core matching + synonym dictionary must continue working without crashing. |
| **Explainability** | Every score and match must be traceable—no "black box" recommendations. |
| **Maintainability** | Modular Django REST backend and React frontend with clear folder separation and beginner-friendly comments. |
| **Portability** | Runs locally on a standard laptop using SQLite with no paid cloud services or API keys required. |

---

## 5. Realistic MVP Scope (1–2 Weeks)

To finish comfortably within 1–2 weeks and preserve time for testing, the 5-page report, and the demo video, the scope is strictly defined:

### In Scope (Build This)
- Curated seed dataset of **40–60 practical, everyday recipes** stored in SQLite via a Python seed script.
- Autocomplete ingredient input + one-click "Leftover / Use Soon" toggle.
- Saving the user's current pantry list in browser `localStorage` (so refreshing the page does not lose typed items).
- Deterministic Python ranking engine + controlled synonym map + Hugging Face `all-MiniLM-L6-v2` semantic fallback.
- Recipe list with match %, available/missing/optional badges, "Why recommended" summary, search, and time/difficulty filters.
- Recipe detail modal or page with instructions, cooking time, difficulty, and servings.

### Out of Scope (Do Not Build for POC)
- User registration, login, or JWT authentication.
- Nutrition/calorie calculators or grocery store pricing/delivery APIs.
- Camera/OCR receipt scanning or voice input.
- Payment gateways or custom user-submitted recipe management dashboards (built-in Django Admin can be used behind the scenes if needed).

---

## 6. User Roles

User roles are kept minimal so there is zero friction during evaluation and live demonstration:

1. **Home Cook (Primary User):** Anyone using the web app to enter ingredients, mark leftovers, browse ranked recipes, filter results, and view cooking instructions. No login required.
2. **System Admin / Developer (Optional, Built-in Django Admin):** Used only behind the scenes during development to inspect or update the seed recipe and ingredient catalog if needed.

---

## 7. User Flow

1. **Landing / Pantry Input:** User opens Smart Pantry, sees a clean input box with ingredient suggestions (plus optional quick-add sample chips like *"Tomato, Onion, Egg, Leftover Rice"* for fast testing).
2. **Tag Leftovers:** User adds ingredients (e.g., *capsicum*, *cooked rice*, *garlic*) and toggles the **"Leftover / Use Soon"** flag on *cooked rice*.
3. **Request Matches:** User clicks **"Find Recipes"**.
4. **Review Ranked Results:** User sees recipes sorted best-first, displaying:
   - Match % badge (e.g., `100%` or `75%`)
   - Explanation banner (e.g., *"Uses your leftover cooked rice • Ready in 15 mins"*)
   - Color-coded ingredient groups: **Available** (green), **Missing** (red/orange), **Optional** (gray)
5. **Filter & Refine:** User filters by difficulty (*Easy*) or time (*Under 20 mins*), or adds/removes ingredients to update rankings.
6. **Cook:** User clicks **"View Recipe"** to read step-by-step cooking instructions.

```mermaid
flowchart TD
    A["Open Smart Pantry Web App"] --> B["Enter Available Ingredients"]
    B --> C["Mark Leftover / Use-Soon Items"]
    C --> D["Click Find Recipes"]
    D --> E["Backend Matches & Ranks Recipes"]
    E --> F["View Ranked Recipes with Match %, Missing & Optional Items"]
    F --> G{"Want to refine?"}
    G -- "Filter by time / difficulty" --> F
    G -- "Add or remove ingredients" --> B
    G -- "Pick a recipe" --> H["Open Recipe Instructions & Cook"]
```

---

## 8. System Architecture

The application is structured into **4 simple layers**:

1. **Frontend (React):** Renders the UI, stores the user's current pantry list in browser `localStorage`, sends API requests via `fetch`/`axios`, and displays ranked recipe cards.
2. **Backend API (Django + Django REST Framework):** Receives HTTP requests, validates payloads, and delegates to the recommendation service.
3. **Recommendation & Matching Engine (Python + Optional Hugging Face):**
   - **Step A (Ingredient Matcher):** Maps user input to canonical database ingredients using exact match → controlled synonym dictionary → optional Hugging Face cosine similarity.
   - **Step B (Scorer & Ranker):** Runs the pure-Python formula to score recipes, track leftovers used, separate available/missing/optional ingredients, and build the explanation text.
4. **Database (SQLite):** Stores canonical ingredients, synonyms, recipes, and recipe-ingredient mappings.

```mermaid
flowchart LR
    U["User Browser (React UI)"] -- "JSON over HTTP (REST API)" --> API["Django REST Framework"]
    API --> NORM["Ingredient Matcher (Exact + Synonym Map)"]
    NORM -. "If unknown & AI enabled" .-> HF["Hugging Face (all-MiniLM-L6-v2)"]
    HF -. "Validated Similarity >= 0.78" .-> NORM
    NORM --> RANK["Python Ranking & Explanation Engine"]
    API <--> DB[("SQLite Database")]
    RANK <--> DB
```

---

## 9. Database Schema

Only **4 normalized tables** are needed in SQLite. Keeping the user's temporary pantry in React `localStorage` avoids extra user/session tables.

```mermaid
erDiagram
    INGREDIENT ||--o{ INGREDIENT_SYNONYM : "has aliases"
    INGREDIENT ||--o{ RECIPE_INGREDIENT : "used in"
    RECIPE ||--o{ RECIPE_INGREDIENT : "requires"

    INGREDIENT {
        int id PK
        string name UK "Canonical lowercase name (e.g., bell pepper)"
        string category "e.g., vegetable, spice, grain, dairy"
    }

    INGREDIENT_SYNONYM {
        int id PK
        int ingredient_id FK
        string alias UK "Alternative name (e.g., capsicum)"
    }

    RECIPE {
        int id PK
        string title
        text description
        text instructions "Step-by-step cooking instructions"
        int cooking_time_mins
        string difficulty "Easy, Medium, Hard"
        int servings
    }

    RECIPE_INGREDIENT {
        int id PK
        int recipe_id FK
        int ingredient_id FK
        string quantity "e.g., 1 cup, 2 tbsp"
        bool is_optional "False = required, True = optional"
    }
```

### Table Notes
- **`INGREDIENT`:** Stores one canonical lowercase name per ingredient (e.g., `bell pepper`, `red chili powder`).
- **`INGREDIENT_SYNONYM`:** Maps regional/everyday variations (e.g., `capsicum` → `bell pepper`, `chilli powder` → `red chili powder`).
- **`RECIPE`:** Stores recipe metadata and cooking instructions.
- **`RECIPE_INGREDIENT`:** Bridge table linking recipes and ingredients, storing `quantity` and whether the ingredient `is_optional` (so optional garnishes do not penalize required coverage).

---

## 10. API Endpoint Plan

| Method | Endpoint | Purpose | Query / Body Params |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health/` | Health check; reports whether AI matcher is `active` or in `fallback` mode | None |
| `GET` | `/api/ingredients/` | Autocomplete list of known ingredients | `?q=tom` (optional search) |
| `POST` | `/api/recommendations/` | Core endpoint: matches & ranks recipes for the user's pantry | JSON body (see below) |
| `GET` | `/api/recipes/` | Browse/search all recipes | `?q=rice&difficulty=Easy&max_time=30` |
| `GET` | `/api/recipes/<id>/` | Full details & cooking steps for one recipe | Path param `id` |

### Sample `POST /api/recommendations/` Request
```json
{
  "ingredients": [
    { "name": "capsicum", "is_leftover": false },
    { "name": "cooked rice", "is_leftover": true },
    { "name": "garlic", "is_leftover": false }
  ],
  "filters": {
    "max_time": 30,
    "difficulty": "Easy",
    "search": ""
  }
}
```

### Sample Response
```json
{
  "ai_mode": "active",
  "unmatched_inputs": [],
  "recommendations": [
    {
      "id": 4,
      "title": "Quick Garlic Pepper Fried Rice",
      "cooking_time_mins": 15,
      "difficulty": "Easy",
      "servings": 2,
      "score": 80.5,
      "coverage_percent": 75.0,
      "available_ingredients": [
        "bell pepper (matched from capsicum)",
        "cooked rice",
        "garlic"
      ],
      "missing_ingredients": ["soy sauce"],
      "optional_ingredients": ["spring onion"],
      "leftovers_used": ["cooked rice"],
      "explanation": "75% required ingredients matched • Uses 1 leftover item (cooked rice) • Only 1 ingredient missing"
    }
  ]
}
```

---

## 11. Recommendation Algorithm Design

The recommendation logic is deterministic, written in pure Python, and easy to explain.

### Step 1: Count Required, Optional, and Leftover Matches
For each recipe in the database:
- **$R_{\text{total}}$** = Total **required** ingredients (`is_optional = False`)
- **$R_{\text{have}}$** = Number of required ingredients the user has
- **$R_{\text{missing}}$** = $R_{\text{total}} - R_{\text{have}}$
- **$O_{\text{have}}$** = Number of **optional** ingredients the user has
- **$L_{\text{used}}$** = Number of matched ingredients (required or optional) marked as **Leftover / Use Soon**

**Exclusion Rule:** If $R_{\text{have}} = 0$ and $O_{\text{have}} = 0$, skip the recipe so unrelated dishes do not appear.

### Step 2: Calculate Ingredient Coverage
$$\text{Coverage (\%)} = \left(\frac{R_{\text{have}}}{R_{\text{total}}}\right) \times 100$$

### Step 3: Calculate Final Ranking Score
$$\text{Final Score} = \text{Coverage (\%)} + (12 \times L_{\text{used}}) + (3 \times O_{\text{have}}) + (1.5 \times R_{\text{have}}) - (8 \times R_{\text{missing}})$$

### Why Each Term Exists
1. **$\text{Coverage (\%)}$ (0–100):** Main driver—having a higher percentage of required ingredients ranks highest.
2. **$+ 12 \times L_{\text{used}}$ (Leftover Bonus):** Strongly prioritizes recipes that rescue leftover/expiring ingredients.
3. **$+ 3 \times O_{\text{have}}$ (Optional Bonus):** Small bonus when the user also has optional seasonings or garnishes.
4. **$+ 1.5 \times R_{\text{have}}$ (Utilization Tie-Breaker):** If two recipes both have 100% coverage, the one that uses *more* of the user's available ingredients ranks slightly higher.
5. **$- 8 \times R_{\text{missing}}$ (Missing Penalty):** Pushes down recipes that require buying many extra items.

### Worked Example
Suppose the user enters: **Cooked Rice (Leftover)**, **Egg**, **Onion**, **Oil**.
- **Recipe A — Simple Egg Fried Rice** (Required: *Cooked Rice, Egg, Onion, Soy Sauce* [4]; Optional: *Spring Onion* [1])
  - $R_{\text{have}} = 3$, $R_{\text{total}} = 4 \Rightarrow \text{Coverage} = 75\%$
  - $R_{\text{missing}} = 1$ (*Soy Sauce*), $L_{\text{used}} = 1$ (*Cooked Rice*), $O_{\text{have}} = 0$
  - $\text{Score} = 75 + (12 \times 1) + 0 + (1.5 \times 3) - (8 \times 1) = 75 + 12 + 4.5 - 8 = \mathbf{83.5}$
- **Recipe B — Boiled Egg Salad** (Required: *Egg, Lettuce, Cucumber, Mayo, Mustard* [5])
  - $R_{\text{have}} = 1$, $R_{\text{total}} = 5 \Rightarrow \text{Coverage} = 20\%$
  - $R_{\text{missing}} = 4$, $L_{\text{used}} = 0$
  - $\text{Score} = 20 + 0 + 0 + (1.5 \times 1) - (8 \times 4) = 20 + 1.5 - 32 = \mathbf{-10.5}$

**Result:** Recipe A (`83.5`) ranks far above Recipe B (`-10.5`), and the generated explanation states: *"75% required ingredients matched • Uses 1 leftover item (cooked rice) • Only 1 ingredient missing."*

---

## 12. Hugging Face Integration Plan (Safe & Non-Blocking)

AI enhances ingredient matching without replacing the core Python recommendation engine or introducing unsafe substitutions.

### Model Choice
- **`sentence-transformers/all-MiniLM-L6-v2`** (~80 MB, fast on CPU, free and open-source, runs locally with no API keys).

### 3-Tier Matching Pipeline
1. **Tier 1 — Exact & Normalized Match (Python):**
   Lowercase, trim whitespace, remove punctuation, and normalize simple plurals (`tomatoes` → `tomato`).
2. **Tier 2 — Controlled Synonym Table (Python + SQLite):**
   Look up `IngredientSynonym` (e.g., `capsicum` → `bell pepper`, `curd` → `yogurt`, `chilli powder` → `red chili powder`, `coriander` → `cilantro`).
3. **Tier 3 — AI Semantic Similarity with Guardrails (Hugging Face):**
   - **Startup Precomputation:** Precompute embeddings for all canonical ingredients in SQLite once at server startup (fast, sub-second for ~100 ingredients).
   - **Matching:** For unknown user phrases, compute cosine similarity against canonical ingredient embeddings.
   - **Safety Guardrails:**
     - Accept only if cosine similarity **$\ge 0.78$**.
     - Apply a small **incompatible-modifier / false-friend check** (e.g., block *sweet potato* ↔ *potato*, *coconut milk* ↔ *milk*, or mismatches involving modifiers like *powder*, *sauce*, *oil*, *paste*).
     - Display transparency note in the UI (e.g., `"Matched 'red chilli' → 'red chili powder' (AI)"`).
4. **Graceful Fallback:** Wrap model loading in `try / except`. If `sentence-transformers` is missing or fails to load, set `ai_mode = "fallback"` and continue serving Tiers 1 & 2 seamlessly.

---

## 13. Agile Development Task Breakdown (5 Iterations / 10–14 Days)

| Iteration | Timeline | Focus | Tasks & Deliverables | Suggested Git Commits |
| :--- | :--- | :--- | :--- | :--- |
| **Iteration 1** | Days 1–2 | **Requirements & System Design** | Finalize plan, DB schema, curate 40–60 seed recipes + synonym list, set up Git repo & `README.md`. | `docs: add project plan, architecture and schema` |
| **Iteration 2** | Days 3–5 | **Backend & Ranking Engine** | Create Django + DRF + SQLite project, models, migrations, `seed_data` command, Tier 1 & 2 matcher, ranking engine, API endpoints, verify in Postman. | `feat(backend): add models and seed recipes`<br>`feat(api): implement recommendation ranking engine` |
| **Iteration 3** | Days 6–8 | **Frontend (React)** | Set up React app, pantry input + autocomplete + leftover toggle + `localStorage`, recipe cards (available/missing/optional + explanation), search/filters, recipe detail modal. | `feat(frontend): add pantry input and leftover tags`<br>`feat(frontend): add recipe cards, filters and detail modal` |
| **Iteration 4** | Days 9–10 | **Hugging Face Integration** | Integrate `all-MiniLM-L6-v2`, startup embedding cache, Tier 3 similarity + guardrails + fallback mode, AI match badge in UI. | `feat(ai): integrate MiniLM semantic matching with fallback` |
| **Iteration 5** | Days 11–14 | **Testing, Docs & Submission** | Automated unit/API tests, Postman test collection, UI polish, **5-page Project Report**, **3–5 min Demo Video**. | `test: add unit and API tests for ranking and matching`<br>`docs: finalize README and testing documentation` |

---

## 14. GitHub Repository Structure

```text
smart-pantry/
├── PROJECT_PLAN.md               # Complete planning & design document
├── README.md                     # Setup instructions, screenshots, tech stack
├── .gitignore                    # Ignore venv, node_modules, db.sqlite3, __pycache__
├── docs/
│   ├── architecture.md           # System diagrams & notes for report
│   └── test_cases.md             # Manual & Postman test case documentation
├── backend/
│   ├── manage.py
│   ├── requirements.txt          # django, djangorestframework, django-cors-headers, sentence-transformers
│   ├── smart_pantry/             # Django project settings & root urls.py
│   └── recipes/                  # Main Django app
│       ├── models.py             # Ingredient, IngredientSynonym, Recipe, RecipeIngredient
│       ├── serializers.py        # DRF serializers
│       ├── views.py              # API endpoints
│       ├── urls.py               # App routes
│       ├── management/
│       │   └── commands/
│       │       └── seed_data.py  # Populates recipes, ingredients & synonyms
│       ├── services/
│       │   ├── matcher.py        # Tier 1 + Tier 2 + Tier 3 (Hugging Face) + fallback
│       │   └── recommender.py    # Scoring, ranking & explanation generator
│       └── tests.py              # Unit & API tests
└── frontend/
    ├── package.json
    ├── index.html
    └── src/
        ├── App.jsx
        ├── api/                  # API helper functions
        └── components/
            ├── PantryInput.jsx   # Add/remove ingredients + leftover toggle
            ├── FilterBar.jsx     # Search, max time, difficulty filters
            ├── RecipeCard.jsx    # Match %, badges, explanation
            └── RecipeModal.jsx   # Instructions, cooking time, servings
```

---

## 15. Testing Strategy

1. **Automated Unit Tests (`backend/recipes/tests.py` using Django `TestCase` / `pytest`):**
   - **Normalizer & Synonyms:** Verify `"Capsicum "` resolves to `"bell pepper"`.
   - **Ranking Formula:** Verify a recipe using a leftover ingredient outranks an equal-coverage recipe without leftovers, and verify missing-ingredient penalties.
   - **Edge Cases:** Empty pantry returns empty recommendations cleanly; unknown ingredients do not crash; optional ingredients do not distort required coverage %.
   - **Fallback Mode:** Simulate AI model unavailability and verify Tiers 1 & 2 continue returning valid ranked results.
2. **API Integration Tests (DRF `APITestCase` + Postman):**
   - Verify status codes and response payloads for `GET /api/health/`, `GET /api/ingredients/?q=tom`, `POST /api/recommendations/`, and `GET /api/recipes/1/`.
   - Capture Postman screenshots for inclusion in the project report.
3. **Manual UI / End-to-End Checklist:**
   - Add 3+ ingredients → toggle 1 as leftover → confirm ranked order and explanation banner.
   - Test synonym (`capsicum`) and minor text variation (`red chilli`) → confirm match works and badge displays clearly.
   - Apply `Easy` + `<= 20 mins` filter → confirm results update accurately.
   - Refresh browser → confirm `localStorage` retains pantry items.

---

## 16. PiOne Assessment Deliverables Plan

### A. 5-Page Project Report Outline
1. **Page 1 — Problem Identification, Scope & Objectives:** Problem statement, who faces it, why it matters, MVP scope vs. out-of-scope.
2. **Page 2 — Technology Selection & UX/User Flow:** Why React, Django DRF, SQLite, and `all-MiniLM-L6-v2` were chosen; UX decisions (zero-login flow, leftover tags, color-coded ingredients); User Flow diagram.
3. **Page 3 — System Architecture, Database & Algorithm:** Architecture diagram, 4-table ER diagram, transparent ranking formula, and safe 3-tier AI integration.
4. **Page 4 — Business Application & Expected Results:** Real-world applications (home consumers, grocery/meal-kit cross-selling for missing 1–2 items, smart kitchen apps), measurable impact (leftover utilization, reduced waste/extra purchases).
5. **Page 5 — Software Development Practices, Testing & Future Scope:** Agile 5-iteration summary, Git commit discipline, test results summary, and Phase 2 improvements (user accounts, expiry date reminders, dietary filters).

### B. 3–5 Minute Demo Video Script Outline
- **0:00–0:45 (Problem & Solution):** Introduce the everyday kitchen/leftover waste problem and Smart Pantry's goal.
- **0:45–1:30 (Tech Stack & Architecture):** Briefly show architecture diagram (React + Django + SQLite + Hugging Face `all-MiniLM-L6-v2` with Python fallback).
- **1:30–3:30 (Live Working POC Demo):**
  1. Add ingredients including a synonym (`capsicum`) and mark one item as **Leftover / Use Soon**.
  2. Show ranked recipes, match %, available/missing/optional breakdown, and *"Why recommended"* explanation.
  3. Toggle filters (`Easy`, `<= 20 mins`) and open a recipe's instructions modal.
- **3:30–4:30 (Business Value & Closing):** Explain real-world value (food waste reduction, grocery integration potential) and summarize testing & learnings.
