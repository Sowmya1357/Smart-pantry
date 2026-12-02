# Technical Architecture Document (TAD) — Smart Pantry (POC)

**Document Version:** 1.0 (POC Edition)  
**Based On:** [PRD.md](file:///d:/Smart_Pantry/PRD.md)  
**Author:** Sowmya  
**Target Context:** PiOne Technologies Internship Project-Based Assessment  

> **Scope Reminder:** This TAD describes a clean, beginner-friendly **Proof of Concept (POC)** architecture built for local execution and demonstration. It prioritizes clarity, fast development, and reliability over production infrastructure (no auth servers, Redis, Docker, or cloud orchestration).

---

## 1. Architectural Principles

1. **Deterministic Core First:** The Python matching and ranking engine runs independently of AI. If the Hugging Face model is unavailable, the system seamlessly switches to fallback mode (`Exact + Synonym`).
2. **Stateless Backend + Browser Persistence:** No user accounts or server-side sessions are required. The React frontend persists the user's current pantry list in `localStorage` and sends it to the API on demand.
3. **Explainable Logic:** Every score, match percentage, and synonym/AI mapping is returned explicitly in the API response so the UI can explain *why* a recipe was recommended.
4. **Fast Startup & Low Overhead:** Heavy operations (like loading `all-MiniLM-L6-v2` and computing canonical ingredient embeddings) happen only once in memory via a lazy singleton—not on every request and not during Django CLI commands like `migrate` or `seed_data`.

---

## 2. High-Level System Architecture

```mermaid
flowchart LR
    subgraph Client ["Frontend (Browser - React + Vite)"]
        UI["Single-Page UI & Recipe Modal"]
        LS[("localStorage (Pantry State)")]
        UI <--> LS
    end

    subgraph Backend ["Backend (Django + Django REST Framework)"]
        API["REST API Views & Serializers"]
        MATCH["Ingredient Matcher (services/matcher.py)"]
        REC["Ranking Engine (services/recommender.py)"]
        HF["Hugging Face Engine (all-MiniLM-L6-v2 Singleton)"]
        DB[("SQLite (db.sqlite3)")]
    end

    UI -- "HTTP JSON (localhost:8000)" --> API
    API --> MATCH
    MATCH -. "Tier 3 (Optional, >= 0.78 + Guardrails)" .-> HF
    MATCH --> REC
    API <--> DB
    REC <--> DB
    HF -. "Loads canonical ingredients once" .-> DB
```

---

## 3. Technology Stack & Rationale

| Layer | Technology | Why Chosen for POC |
| :--- | :--- | :--- |
| **Frontend** | React (via Vite), HTML5, CSS3, JavaScript | Fast setup, clean component structure (`PantryInput`, `FilterBar`, `RecipeCard`, `RecipeModal`), reactive filtering. |
| **Backend** | Python 3.x, Django, Django REST Framework | Rapid development, clean ORM, built-in validation, easy JSON APIs, and `TestCase`/`APITestCase` support. |
| **Database** | SQLite (`db.sqlite3`) | Zero-setup file-based relational DB ideal for local POCs and quick seeding. |
| **AI / NLP** | Hugging Face `sentence-transformers/all-MiniLM-L6-v2` | Lightweight (~80 MB), runs locally on CPU without paid API keys, handles semantic ingredient similarity. |
| **CORS** | `django-cors-headers` | Allows React dev server (`localhost:5173`) to call Django API (`localhost:8000`) locally. |
| **Testing** | Django Test Framework + Postman | Automated unit/API tests plus visual API verification for report screenshots. |

---

## 4. Codebase & Module Structure

```text
smart-pantry/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── smart_pantry/
│   │   ├── settings.py           # Installed apps, CORS, SQLite config
│   │   └── urls.py               # Routes /api/ to recipes.urls
│   └── recipes/
│       ├── models.py             # 4 SQLite tables
│       ├── serializers.py        # Request validation & response formatting
│       ├── views.py              # Health, Ingredients, Recommendations, Recipes endpoints
│       ├── urls.py               # Endpoint URL patterns
│       ├── management/commands/
│       │   └── seed_data.py      # Idempotent script loading 20–25 recipes & synonyms
│       ├── services/
│       │   ├── matcher.py        # 3-tier ingredient resolver + AI singleton + guardrails
│       │   └── recommender.py    # Scoring, ranking, breakdown, explanation builder
│       └── tests.py              # Unit tests & API integration tests
└── frontend/
    ├── package.json
    └── src/
        ├── App.jsx               # Main state & layout orchestration
        ├── api/client.js         # Fetch wrappers for backend endpoints
        └── components/
            ├── PantryInput.jsx   # Autocomplete input, sample chips, leftover toggle
            ├── FilterBar.jsx     # Search, max cooking time, difficulty filters
            ├── RecipeCard.jsx    # Match %, explanation, color-coded ingredient chips
            └── RecipeModal.jsx   # Full recipe instructions & quantities
```

---

## 5. Data Architecture (SQLite Schema)

### Entity-Relationship Diagram

```mermaid
erDiagram
    INGREDIENT ||--o{ INGREDIENT_SYNONYM : "has aliases"
    INGREDIENT ||--o{ RECIPE_INGREDIENT : "referenced in"
    RECIPE ||--o{ RECIPE_INGREDIENT : "contains"

    INGREDIENT {
        int id PK
        string name UK "Canonical lowercase name"
        string category "vegetable, grain, protein, spice, dairy, pantry"
    }

    INGREDIENT_SYNONYM {
        int id PK
        int ingredient_id FK
        string alias UK "Lowercase alias (e.g., capsicum)"
    }

    RECIPE {
        int id PK
        string title
        text description
        text instructions "Newline-separated cooking steps"
        int cooking_time_mins
        string difficulty "Easy | Medium | Hard"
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

### Django Model Notes
- **`Ingredient.name`** and **`IngredientSynonym.alias`** are always stored in trimmed lowercase (`unique=True`) to simplify exact lookups.
- **`RecipeIngredient`** enforces `unique_together = ("recipe", "ingredient")` so the same ingredient is never duplicated within one recipe.
- **`Recipe.difficulty`** uses restricted choices (`Easy`, `Medium`, `Hard`).
- **Frontend `localStorage` Key:** `smart_pantry_items` stores an array of objects:
  ```json
  [
    { "name": "cooked rice", "is_leftover": true },
    { "name": "capsicum", "is_leftover": false }
  ]
  ```

---

## 6. REST API Specification

Base URL (local): `http://127.0.0.1:8000/api`

### 6.1 `GET /api/health/`
- **Purpose:** Verify backend status and whether the Hugging Face matcher loaded successfully.
- **Response (`200 OK`):**
  ```json
  {
    "status": "ok",
    "ai_mode": "active",
    "recipe_count": 24,
    "ingredient_count": 68
  }
  ```
  *(If `sentence-transformers` is unavailable, `ai_mode` returns `"fallback"`.)*

### 6.2 `GET /api/ingredients/?q=<prefix>`
- **Purpose:** Power the frontend autocomplete dropdown. Returns matching `Ingredient` names (and optionally matching aliases mapped to canonical names).
- **Response (`200 OK`):**
  ```json
  {
    "ingredients": ["tomato", "tomato puree"]
  }
  ```

### 6.3 `POST /api/recommendations/`
- **Purpose:** Resolve user pantry inputs, filter recipes, score/rank matches, and return explainable results.
- **Request Validation (`serializers.py`):**
  - `ingredients`: list of `{ "name": str, "is_leftover": bool }` (empty list allowed → returns `recommendations: []`).
  - `filters` (optional): `{ "max_time": int | null, "difficulty": "Easy" | "Medium" | "Hard" | "", "search": str }`.
- **Response (`200 OK`):**
  ```json
  {
    "ai_mode": "active",
    "matched_inputs": [
      {
        "input": "capsicum",
        "matched_to": "bell pepper",
        "match_type": "synonym",
        "is_leftover": false
      }
    ],
    "unmatched_inputs": [],
    "recommendations": [
      {
        "id": 4,
        "title": "Quick Garlic Pepper Fried Rice",
        "description": "Fast stir-fried rice using leftover rice and crunchy peppers.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "score": 80.5,
        "coverage_percent": 75.0,
        "available_ingredients": [
          { "name": "bell pepper", "quantity": "1 medium", "matched_from": "capsicum", "match_type": "synonym", "is_leftover": false },
          { "name": "cooked rice", "quantity": "2 cups", "matched_from": "cooked rice", "match_type": "exact", "is_leftover": true },
          { "name": "garlic", "quantity": "3 cloves", "matched_from": "garlic", "match_type": "exact", "is_leftover": false }
        ],
        "missing_ingredients": [
          { "name": "soy sauce", "quantity": "1 tbsp" }
        ],
        "optional_ingredients": [
          { "name": "spring onion", "quantity": "2 tbsp", "available": false }
        ],
        "leftovers_used": ["cooked rice"],
        "explanation": "75% required ingredients matched • Uses 1 leftover item (cooked rice) • Only 1 ingredient missing"
      }
    ]
  }
  ```
- **Error (`400 Bad Request`):** Returned if payload structure is invalid (e.g., `ingredients` is not a list or `max_time` is negative).

### 6.4 `GET /api/recipes/` & `GET /api/recipes/<id>/`
- **`GET /api/recipes/`** supports `?q=`, `?difficulty=`, `?max_time=` for browsing all seed recipes.
- **`GET /api/recipes/<id>/`** returns full `instructions` (as a clean list of steps or newline text) and full ingredient quantities (`404 Not Found` if ID does not exist).

---

## 7. Ingredient Matching & AI Design (`services/matcher.py`)

### 7.1 3-Tier Resolution Pipeline

```mermaid
flowchart TD
    IN["User Input (e.g. 'Capsicums ')"] --> N["Normalize: lowercase, trim, strip punctuation, simple singularize"]
    N --> T1{"Tier 1: Exact match in Ingredient table?"}
    T1 -- "Yes" --> OUT1["Return canonical ingredient (match_type = exact)"]
    T1 -- "No" --> T2{"Tier 2: Match in IngredientSynonym table?"}
    T2 -- "Yes" --> OUT2["Return canonical ingredient (match_type = synonym)"]
    T2 -- "No" --> AI_CHK{"Is AI model available?"}
    AI_CHK -- "No (fallback)" --> MISS["Return unmatched"]
    AI_CHK -- "Yes" --> T3["Tier 3: Cosine similarity vs precomputed canonical embeddings"]
    T3 --> GUARD{"Similarity >= 0.78 AND passes safety guardrails?"}
    GUARD -- "Yes" --> OUT3["Return canonical ingredient (match_type = ai)"]
    GUARD -- "No" --> MISS
```

### 7.2 Normalization Rules (Tier 1)
1. Convert to lowercase and collapse extra whitespace.
2. Strip basic punctuation (`-`, `,`, `.`).
3. Apply simple, safe plural normalization only if exact word isn't found (e.g., strip trailing `es` for words like `tomatoes`/`potatoes` → `tomato`/`potato`, or trailing `s` like `onions`/`eggs` → `onion`/`egg`, excluding words like `hummus` or `oats`).

### 7.3 Hugging Face Singleton & Startup Performance
- Use a module-level lazy singleton (`_AIMatcher`) initialized on the first recommendation/health check call (wrapped in `try/except`).
- **Why lazy singleton?** Django management commands (`makemigrations`, `migrate`, `seed_data`, `test` with AI mocked) stay instant and don't waste time loading PyTorch when not needed.
- On initialization, load `SentenceTransformer("all-MiniLM-L6-v2")` once, encode all canonical `Ingredient.name` strings into a single normalized matrix, and keep it cached in memory.
- If `import sentence_transformers` or model loading fails (e.g., offline or missing package), log a warning and set `ai_mode = "fallback"`.

### 7.4 Safety Guardrails for Tier 3
Semantic vectors alone can confuse culinary ingredients that share words (e.g., *sweet potato* vs. *potato*). To prevent unsafe swaps:
1. **High Cosine Threshold:** Only accept matches with cosine similarity **$\ge 0.78$**.
2. **Modifier Conflict Check:** Define critical culinary modifiers (`powder`, `sauce`, `oil`, `paste`, `milk`, `butter`, `flour`, `seeds`, `vinegar`, `cheese`). If one string contains a modifier that the other lacks (e.g., `garlic` vs `garlic powder`, `coconut` vs `coconut milk`), reject the AI match.
3. **Explicit Blocklist Pairs:** Block known false friends (e.g., `{sweet potato, potato}`, `{coconut milk, milk}`, `{almond milk, milk}`, `{peanut butter, butter}`).
4. **UI Transparency:** Always return `"matched_from"` and `"match_type"` so the user sees `"bell pepper (matched from capsicum)"`.

---

## 8. Ranking Engine Design (`services/recommender.py`)

### Execution Steps
1. **Resolve Inputs:** Pass all user ingredients through `matcher.py`. If two inputs resolve to the same canonical ingredient (e.g., `"tomato"` and `"tomatoes"`), merge them and keep `is_leftover = True` if either was marked leftover.
2. **Fetch Recipes Efficiently:** Query `Recipe.objects.prefetch_related("recipe_ingredients__ingredient")` and apply optional SQL filters (`difficulty`, `cooking_time_mins__lte`, `title__icontains`) first.
3. **Evaluate Each Recipe:**
   - Partition `recipe_ingredients` into **Required** (`is_optional=False`) and **Optional** (`is_optional=True`).
   - Compute:
     - $R_{\text{total}}$ = count of required ingredients (guard against `0` just in case)
     - $R_{\text{have}}$ = count of required ingredients present in user's matched set
     - $R_{\text{missing}} = R_{\text{total}} - R_{\text{have}}$
     - $O_{\text{have}}$ = count of optional ingredients present in user's matched set
     - $L_{\text{used}}$ = count of matched ingredients (required or optional) where `is_leftover == True`
   - **Skip** recipe if $R_{\text{have}} == 0$ and $O_{\text{have}} == 0$.
   - Compute:
     $$\text{Coverage (\%)} = \text{round}\left(\frac{R_{\text{have}}}{R_{\text{total}}} \times 100,\ 1\right)$$
     $$\text{Score} = \text{round}\big(\text{Coverage} + (12 \times L_{\text{used}}) + (3 \times O_{\text{have}}) + (1.5 \times R_{\text{have}}) - (8 \times R_{\text{missing}}),\ 1\big)$$
4. **Generate Deterministic Explanation:** Build a concise bullet-separated string from real counts:
   - Part 1: `"{coverage_percent}% required ingredients matched"`
   - Part 2 (if $L_{\text{used}} > 0$): `"Uses {L_used} leftover item(s) ({names})"`
   - Part 3: If $R_{\text{missing}} == 0$ → `"All required ingredients available!"`; else → `"Only {R_missing} ingredient(s) missing"` (or `"{R_missing} ingredients missing"`).
5. **Sort:** Order results by `(-score, -coverage_percent, cooking_time_mins, title)`.

---

## 9. Frontend Technical Design (React)

### State Flow in `App.jsx`
- `pantryItems`: Initialized from `localStorage.getItem("smart_pantry_items")`; synced back on every add/remove/leftover toggle via `useEffect`.
- `filters`: `{ search: "", difficulty: "", maxTime: "" }`.
- `recommendations`, `unmatchedInputs`, `aiMode`: Updated from `POST /api/recommendations/`.
- `selectedRecipe`: Holds the recipe ID/object for `RecipeModal` when a user clicks **"View Recipe"**.
- `loading` & `error`: Handles spinner and friendly inline error messages if backend is stopped.

### Key UX Details
- **Zero-Login Demo Speed:** Include a **"Load Sample Pantry"** button that populates 4 realistic items (e.g., *cooked rice (leftover)*, *capsicum*, *onion*, *egg*) in one click during demos.
- **Visual Clarity:** Use distinct badge colors:
  - Green = Available
  - Orange/Red = Missing (Required)
  - Gray = Optional
  - Amber/Purple = Leftover / Use Soon

---

## 10. Security, Validation & Error Handling (POC Scope)

- **CORS:** Allow only local React dev origins (`http://localhost:5173`, `http://127.0.0.1:5173`) in `settings.py`.
- **SQL Injection Protection:** All database reads use Django ORM parameterized queries.
- **Input Validation:** DRF serializers validate types, empty strings, and numeric filter ranges; malformed payloads return `400 Bad Request`.
- **Graceful Degradation:** Backend catches Hugging Face import/inference exceptions so users never see a `500 Internal Server Error` due to AI issues.

---

## 11. Testing & Verification Plan

| Test Layer | Tool | What Is Verified |
| :--- | :--- | :--- |
| **Unit Tests** | Django `TestCase` (`recipes/tests.py`) | Normalization (`tomatoes` → `tomato`), synonym lookup (`capsicum` → `bell pepper`), ranking priority (leftover boost, missing penalty), AI safety guardrails (blocking *sweet potato* ↔ *potato*), and fallback mode when AI is disabled. |
| **API Tests** | DRF `APITestCase` + Postman | `GET /api/health/`, `GET /api/ingredients/?q=`, `POST /api/recommendations/` (valid, empty, filtered, bad payload `400`), `GET /api/recipes/<id>/` (`200` and `404`). |
| **E2E Smoke Check** | Browser Manual Checklist | Autocomplete, leftover toggle, `localStorage` persistence across refresh, filter updates, recipe modal display. |
