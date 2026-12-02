# Work Breakdown Structure (WBS) — Smart Pantry (POC)

**Document Version:** 1.0 (POC Edition)  
**Aligned With:** [PROJECT_PLAN.md](file:///d:/Smart_Pantry/PROJECT_PLAN.md) | [PRD.md](file:///d:/Smart_Pantry/PRD.md) | [TAD.md](file:///d:/Smart_Pantry/TAD.md)  
**Author:** Sowmya  
**Target Context:** PiOne Technologies Internship Project-Based Assessment  
**Methodology:** Agile Iterative Development (5 Iterations)

---

## 1. Visual WBS Hierarchy

```mermaid
flowchart TD
    ROOT["Smart Pantry POC (100%)"]

    ROOT --> W1["1.0 Planning & Setup"]
    ROOT --> W2["2.0 Backend & Core Engine"]
    ROOT --> W3["3.0 Frontend UI (React)"]
    ROOT --> W4["4.0 AI Integration & Testing"]
    ROOT --> W5["5.0 Docs & PiOne Submission"]

    W1 --> W1_1["1.1 Plan, PRD, TAD, WBS"]
    W1 --> W1_2["1.2 Env Check (Python, Node, Git)"]
    W1 --> W1_3["1.3 Git Init & Repo Skeleton"]

    W2 --> W2_1["2.1 Django + DRF Setup"]
    W2 --> W2_2["2.2 SQLite Models & Migrations"]
    W2 --> W2_3["2.3 Seed Recipes & Synonyms"]
    W2 --> W2_4["2.4 Tier 1 & 2 Matcher"]
    W2 --> W2_5["2.5 Ranking & Explanation Engine"]
    W2 --> W2_6["2.6 REST APIs & Postman Check"]

    W3 --> W3_1["3.1 React (Vite) & API Client"]
    W3 --> W3_2["3.2 PantryInput & localStorage"]
    W3 --> W3_3["3.3 FilterBar Component"]
    W3 --> W3_4["3.4 RecipeCard & Badges"]
    W3 --> W3_5["3.5 RecipeModal & Styling"]

    W4 --> W4_1["4.1 MiniLM Model Singleton"]
    W4 --> W4_2["4.2 Guardrails & Fallback Mode"]
    W4 --> W4_3["4.3 Unit & API Tests"]
    W4 --> W4_4["4.4 E2E Smoke Test & Screenshots"]

    W5 --> W5_1["5.1 README & Test Cases Doc"]
    W5 --> W5_2["5.2 5-Page Project Report"]
    W5 --> W5_3["5.3 3-5 Min Demo Video"]
    W5 --> W5_4["5.4 Final GitHub Push & Review"]
```

---

## 2. Detailed Work Breakdown (5 Agile Iterations)

### Phase 1.0 — Planning & Setup
| WBS ID | Task | Deliverable / Output | Iteration | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1.1** | Create Project Plan, PRD, TAD & WBS | `PROJECT_PLAN.md`, `PRD.md`, `TAD.md`, `WBS.md` | Iteration 1 | — | **Done** |
| **1.2** | Verify local environment | Working `python`, `pip`, `node`, `npm`, `git` versions | Iteration 1 | 1.1 | Pending |
| **1.3** | Initialize Git & repository structure | `.git`, `.gitignore`, `backend/`, `frontend/`, `docs/` | Iteration 1 | 1.2 | Pending |

### Phase 2.0 — Backend & Core Recommendation Engine (Django + DRF)
| WBS ID | Task | Deliverable / Output | Iteration | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **2.1** | Set up Python venv, Django, DRF & CORS | `backend/requirements.txt`, `smart_pantry/settings.py` | Iteration 2 | 1.3 | Pending |
| **2.2** | Create 4 SQLite models & run migrations | `Ingredient`, `IngredientSynonym`, `Recipe`, `RecipeIngredient` | Iteration 2 | 2.1 | Pending |
| **2.3** | Write idempotent seed script | `seed_data.py` loading curated recipes + common synonyms | Iteration 2 | 2.2 | Pending |
| **2.4** | Build Tier 1 & 2 ingredient matcher | `services/matcher.py` (normalization + synonym lookup) | Iteration 2 | 2.2 | Pending |
| **2.5** | Build Python ranking & explanation engine | `services/recommender.py` (coverage, leftover boost, missing penalty, explanation text) | Iteration 2 | 2.4 | Pending |
| **2.6** | Implement REST APIs & verify in Postman | `/api/health/`, `/api/ingredients/`, `/api/recommendations/`, `/api/recipes/`, `/api/recipes/<id>/` | Iteration 2 | 2.5 | Pending |

### Phase 3.0 — Frontend Application (React + Vite)
| WBS ID | Task | Deliverable / Output | Iteration | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **3.1** | Set up React (Vite) app & API client | `frontend/` scaffold + `src/api/client.js` | Iteration 3 | 1.3 | Pending |
| **3.2** | Build `PantryInput.jsx` | Autocomplete input, sample chips button, add/remove, leftover toggle, `localStorage` persistence | Iteration 3 | 2.6, 3.1 | Pending |
| **3.3** | Build `FilterBar.jsx` | Recipe search input, difficulty dropdown, max cooking time filter | Iteration 3 | 3.1 | Pending |
| **3.4** | Build `RecipeCard.jsx` & results grid | Match % badge, leftover highlight, "Why recommended" banner, Available/Missing/Optional chips, AI/synonym match note | Iteration 3 | 3.2 | Pending |
| **3.5** | Build `RecipeModal.jsx` & clean CSS | Modal showing servings, time, difficulty, quantities, step-by-step instructions + clean responsive styling | Iteration 3 | 3.4 | Pending |

### Phase 4.0 — Hugging Face AI Integration & Testing
| WBS ID | Task | Deliverable / Output | Iteration | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **4.1** | Integrate `all-MiniLM-L6-v2` singleton | Lazy-loaded `SentenceTransformer` + precomputed DB embeddings in `matcher.py` | Iteration 4 | 2.4 | Pending |
| **4.2** | Add AI safety guardrails & fallback mode | Threshold `>= 0.78`, modifier conflict check, false-friend blocklist, `try/except` fallback | Iteration 4 | 4.1 | Pending |
| **4.3** | Write & run automated unit + API tests | `recipes/tests.py` (`TestCase` & `APITestCase` passing) | Iteration 5 | 2.6, 4.2 | Pending |
| **4.4** | E2E smoke check & screenshot capture | Verified full browser flow + UI/Postman screenshots saved for report | Iteration 5 | 3.5, 4.3 | Pending |

### Phase 5.0 — Documentation & PiOne Submission Deliverables
| WBS ID | Task | Deliverable / Output | Iteration | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **5.1** | Finalize `README.md` & `docs/test_cases.md` | Clear local setup steps, feature list, screenshots, test table | Iteration 5 | 4.4 | Pending |
| **5.2** | Write **5-Page Project Report** | Report covering problem, scope, tech, UX/flow, architecture, business value, methodology & tests (PDF) | Iteration 5 | 4.4 | Pending |
| **5.3** | Record **3–5 Minute Demo Video** | Screen recording showing problem, architecture, live POC walkthrough & business value | Iteration 5 | 4.4 | Pending |
| **5.4** | Final GitHub push & submission check | Clean GitHub repo, verified PDF report (<= 5 pages), verified video (3–5 mins) | Iteration 5 | 5.1–5.3 | Pending |

---

## 3. Recommended Git Commit Checkpoints

Making small, meaningful commits after each WBS milestone demonstrates Agile iterative development for the PiOne evaluation:

1. `docs: add project plan, PRD, TAD and WBS` *(after WBS 1.3)*
2. `feat(backend): add Django models and seed recipes with synonyms` *(after WBS 2.3)*
3. `feat(api): implement ingredient matcher, ranking engine and REST endpoints` *(after WBS 2.6)*
4. `feat(frontend): build React pantry input, recipe cards, filters and modal` *(after WBS 3.5)*
5. `feat(ai): integrate MiniLM semantic matching with guardrails and fallback` *(after WBS 4.2)*
6. `test: add unit and API integration tests for matcher and ranking` *(after WBS 4.3)*
7. `docs: finalize README, test cases and architecture notes` *(after WBS 5.1)*

---

## 4. Definition of Done (POC Ready Checklist)

- [ ] Backend runs cleanly with `python manage.py runserver` and seeded SQLite DB.
- [ ] Frontend runs cleanly with `npm run dev` and connects to backend without CORS errors.
- [ ] Entering ingredients + toggling **Leftover / Use Soon** updates recipe order logically.
- [ ] Synonyms (e.g., `capsicum` → `bell pepper`) and AI variations match transparently.
- [ ] App still works in `fallback` mode if Hugging Face is disabled/unavailable.
- [ ] `python manage.py test` passes 100% of unit and API tests.
- [ ] GitHub repository has clean commit history and clear `README.md`.
- [ ] 5-page Project Report (PDF) and 3–5 minute Demo Video are ready for submission.
