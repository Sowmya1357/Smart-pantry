# System Architecture Document (SAD) — Smart Pantry (POC)

**Document Version:** 1.0 (POC Edition)  
**Aligned With:** [PROJECT_PLAN.md](file:///d:/Smart_Pantry/PROJECT_PLAN.md) | [PRD.md](file:///d:/Smart_Pantry/PRD.md) | [TAD.md](file:///d:/Smart_Pantry/TAD.md) | [WBS.md](file:///d:/Smart_Pantry/WBS.md)  
**Author:** Sowmya  
**Target Context:** PiOne Technologies Internship Project-Based Assessment  

---

## 1. Purpose & System Context

This System Architecture Document describes the **structural design, component interactions, runtime data flows, local deployment topology, and architectural trade-offs** of **Smart Pantry**.

At a high level, Smart Pantry is a decoupled **client–server web application** designed to run locally on a single machine as a lightweight Proof of Concept (POC), while demonstrating clean separation of concerns between UI, REST API, deterministic ranking logic, and AI-assisted NLP matching.

### System Context Diagram

```mermaid
flowchart TB
    USER["Home Cook (Browser User)"]
    DEV["Developer / Admin (Optional Django Admin & CLI)"]

    subgraph SMART_PANTRY ["Smart Pantry System (Localhost POC)"]
        FE["React Web Client (localhost:5173)"]
        BE["Django + DRF Backend (localhost:8000)"]
        DB[("SQLite Database (db.sqlite3)")]
    end

    HF_HUB["Hugging Face Model Cache (all-MiniLM-L6-v2, downloaded once)"]

    USER -- "Enters ingredients, marks leftovers, views recipes" --> FE
    FE -- "REST JSON over HTTP" --> BE
    BE <--> DB
    BE -. "Loads local model weights on first AI call" .-> HF_HUB
    DEV -- "Runs seed_data / tests / inspects DB" --> BE
```

---

## 2. Logical Component Architecture

The system is organized into **4 logical layers**, each with a single clear responsibility:

| Layer | Component | Responsibility |
| :--- | :--- | :--- |
| **1. Presentation Layer** | React SPA (`PantryInput`, `FilterBar`, `RecipeCard`, `RecipeModal`) + `localStorage` | Captures pantry items and leftover flags, persists user pantry state locally in the browser, sends recommendation requests, and renders explainable recipe cards. |
| **2. API / Application Layer** | Django REST Framework (`urls.py`, `views.py`, `serializers.py`) | Handles HTTP routing, CORS headers, request payload validation, error formatting (`400`/`404`), and response serialization. |
| **3. Domain Intelligence Layer** | `services/matcher.py` & `services/recommender.py` | **Matcher:** Normalizes text, resolves synonyms, and optionally invokes Hugging Face embeddings with safety guardrails.<br>**Recommender:** Scores recipes using coverage, leftover priority, and missing-item penalties, and builds human-readable explanations. |
| **4. Data Persistence Layer** | SQLite (`db.sqlite3`) via Django ORM | Stores canonical `Ingredient`, `IngredientSynonym`, `Recipe`, and `RecipeIngredient` records. |

### Component Interaction Diagram

```mermaid
flowchart LR
    subgraph Presentation ["Presentation Tier (React)"]
        PI["PantryInput + localStorage"]
        FB["FilterBar"]
        RC["RecipeCard Grid"]
        RM["RecipeModal"]
    end

    subgraph API_Tier ["API Tier (Django REST Framework)"]
        URLS["URL Router (/api/*)"]
        SER["DRF Serializers (Validation)"]
        VIEWS["API Views"]
    end

    subgraph Intelligence ["Domain Intelligence Tier (Python)"]
        NORM["Tier 1: Text Normalizer"]
        SYN["Tier 2: Synonym Resolver"]
        AI["Tier 3: MiniLM Embedding Matcher + Guardrails"]
        RANK["Deterministic Ranking & Explanation Engine"]
    end

    subgraph Data ["Data Tier"]
        ORM["Django ORM"]
        SQLITE[("SQLite (db.sqlite3)")]
    end

    PI --> URLS
    FB --> URLS
    URLS --> VIEWS
    VIEWS <--> SER
    VIEWS --> NORM
    NORM --> SYN
    SYN -. "Unknown term & AI enabled" .-> AI
    NORM --> RANK
    SYN --> RANK
    AI --> RANK
    RANK --> RC
    VIEWS --> RM
    SYN <--> ORM
    AI -. "Initializes canonical vectors once" .-> ORM
    RANK <--> ORM
    ORM <--> SQLITE
```

---

## 3. Runtime Data Flow & Sequence Diagrams

### 3.1 End-to-End Recommendation Flow (Happy Path + AI Fallback)

```mermaid
sequenceDiagram
    actor User
    participant React as React UI
    participant LS as localStorage
    participant API as Django REST View
    participant Matcher as Ingredient Matcher
    participant HF as MiniLM Singleton
    participant Ranker as Ranking Engine
    participant DB as SQLite DB

    User->>React: Adds "capsicum" & "cooked rice (leftover)"
    React->>LS: Save updated pantry list
    User->>React: Clicks "Find Recipes"
    React->>API: POST /api/recommendations/ (ingredients + filters)
    API->>API: Validate JSON via DRF Serializer
    API->>Matcher: Resolve user ingredient names
    Matcher->>DB: Lookup exact & synonym matches (Tier 1 & 2)

    alt Unknown ingredient AND AI is available
        Matcher->>HF: Compute cosine similarity vs cached DB embeddings
        HF-->>Matcher: Top match >= 0.78 (passes guardrails) or None
    else AI unavailable or disabled
        Matcher-->>Matcher: Continue safely in fallback mode (Tier 1 & 2 only)
    end

    Matcher-->>API: Canonical ingredients + match_type + unmatched list
    API->>Ranker: Score & filter matching recipes
    Ranker->>DB: Fetch filtered recipes (prefetch_related ingredients)
    DB-->>Ranker: Recipes + RecipeIngredients
    Ranker->>Ranker: Compute coverage %, leftover bonus, missing penalty, explanation
    Ranker-->>API: Sorted recommendations
    API-->>React: 200 OK JSON (ai_mode, matched_inputs, recommendations)
    React-->>User: Render ranked cards with badges & explanation
```

### 3.2 First-Call AI Initialization Flow (Lazy Singleton)

To keep Django CLI commands (`migrate`, `seed_data`, `test`) fast and prevent reloading a neural network on every HTTP request:
1. On server start, the AI model is **not** loaded until the first API request that inspects AI status or needs Tier 3 matching.
2. When initialized, `_AIMatcher` loads `sentence-transformers/all-MiniLM-L6-v2` inside a `try / except` block.
3. All canonical `Ingredient.name` values are fetched from SQLite and encoded into an in-memory embedding matrix once.
4. All subsequent requests reuse the cached embeddings in milliseconds.
5. If loading fails (missing library, offline without cached weights, or memory issue), `_AIMatcher` marks `ai_mode = "fallback"` so the system remains 100% operational.

---

## 4. Subsystem Interfaces & Contracts

| Subsystem | Input | Output | Failure Handling |
| :--- | :--- | :--- | :--- |
| **React API Client (`client.js`)** | Pantry list + filter state | Parsed JSON or friendly error message | Catches network/HTTP errors and shows a non-blocking banner in the UI. |
| **DRF Serializers (`serializers.py`)** | Raw HTTP JSON body | Validated Python `dict` | Returns `400 Bad Request` with field-level validation messages. |
| **Ingredient Matcher (`matcher.py`)** | List of `{ name, is_leftover }` | Resolved canonical ingredients (`match_type`: `exact` / `synonym` / `ai`) + `unmatched_inputs` | Degrades gracefully to Tier 1 & 2 if AI fails; unrecognized inputs are returned in `unmatched_inputs` instead of failing the request. |
| **Ranking Engine (`recommender.py`)** | Resolved ingredients + filters | Sorted recipe objects with `score`, `coverage_percent`, `available`, `missing`, `optional`, `explanation` | Guards against division-by-zero if a recipe has 0 required ingredients; returns empty list cleanly when pantry is empty. |

---

## 5. Local Deployment & Execution Topology

During development and live demonstration, the system runs as **two lightweight local processes** on the same machine:

```text
+-------------------------------------------------------------------+
| Local Machine (Windows / macOS / Linux)                           |
|                                                                   |
|  [Browser] ---> http://localhost:5173 (React + Vite Dev Server)   |
|                        |                                          |
|                        | REST JSON (CORS allowed)                 |
|                        v                                          |
|                 http://127.0.0.1:8000 (Django Dev Server)         |
|                   |-- Python Core (matcher.py + recommender.py)   |
|                   |-- In-Memory MiniLM Embeddings (Singleton)     |
|                   v                                               |
|                 db.sqlite3 (Local SQLite File)                    |
+-------------------------------------------------------------------+
```

- **CORS Boundary:** Django explicitly allows requests from `http://localhost:5173` and `http://127.0.0.1:5173` using `django-cors-headers`.
- **Zero External Runtime Dependencies:** Once the Hugging Face model weights are cached locally (optional), the entire POC runs offline on localhost.

---

## 6. Key Architectural Decisions & Trade-offs

| Decision | Chosen Approach (POC) | Alternative Considered | Rationale |
| :--- | :--- | :--- | :--- |
| **Recommendation Core** | Deterministic Python scoring formula + optional AI matcher | Pure LLM / ChatGPT prompt-based recipe generation | Deterministic scoring guarantees explainable rankings, zero API cost, zero hallucinated recipes, and works offline. |
| **AI Guardrails** | High threshold (`>= 0.78`) + modifier/blocklist checks + visible match tag | Unfiltered nearest-neighbor vector match | Prevents unsafe culinary substitutions (e.g., *sweet potato* ↔ *potato*, *garlic* ↔ *garlic powder*). |
| **Pantry Persistence** | Browser `localStorage` + stateless API | User accounts + JWT + server-side Pantry tables | Eliminates login friction during the POC demo while preserving user convenience across page refreshes. |
| **Database** | SQLite (`db.sqlite3`) | PostgreSQL | Zero installation/configuration overhead; ideal for a local, portable POC. |
| **Recipe Dataset** | Curated idempotent `seed_data.py` script | Live web scraping | Ensures clean, consistent ingredient names, accurate required/optional tags, and reliable demo results. |

---

## 7. Scalability & Future Architecture Evolution

If Smart Pantry transitions from a **POC** to a **production application**, the current modular design allows smooth upgrades without rewriting core logic:

1. **Database & Vector Search:** Migrate from SQLite to **PostgreSQL with `pgvector`** so ingredient embeddings live in the database rather than process memory, scaling to thousands of ingredients and recipes.
2. **User Profiles & Expiry Tracking:** Add authentication (JWT/OAuth) and server-side `UserPantryItem` tables with real expiry dates and automated "use soon" reminders.
3. **Production Deployment:** Serve the React static build via CDN/Nginx, run Django behind Gunicorn/Uvicorn, and deploy in containers.
4. **Expanded Intelligence:** Add dietary filters (vegan, gluten-free, allergies) and grocery delivery API integration for missing ingredients.
