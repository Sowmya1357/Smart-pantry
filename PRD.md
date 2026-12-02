# Product Requirements Document (PRD) — Smart Pantry (POC)

**Document Version:** 1.0 (POC Edition)  
**Author:** Sowmya  
**Target Context:** PiOne Technologies Internship Project-Based Assessment  
**Status:** Ready for Implementation  

> **Important Note:** This PRD defines a **small, meaningful Proof of Concept (POC)** designed for focused iterative development. It intentionally avoids production-level complexity (authentication, cloud scaling, payments, user-generated content) and focuses strictly on demonstrating core problem-solving value.

---

## 1. Product Overview

**Smart Pantry** is a lightweight web application that helps users decide what to cook using ingredients they already have at home—especially **leftover or "use soon" ingredients**—while minimizing extra grocery shopping and food waste.

### POC Goal
Prove that combining a **transparent Python ranking engine**, **leftover prioritization**, and a **lightweight Hugging Face semantic matcher (`all-MiniLM-L6-v2`) with safe fallbacks** produces practical, explainable recipe recommendations in a clean user experience.

---

## 2. Target User & Persona

| Persona | Profile | Key Pain Point | What Success Looks Like |
| :--- | :--- | :--- | :--- |
| **Home Cook (Student / Working Professional)** | Cooks everyday meals at home; has partial groceries and leftover items in the fridge. | Does not know what to cook with random available ingredients; leftovers go unused and spoil. | Opens the app, enters 3–5 ingredients in under 30 seconds, marks leftovers, and immediately sees doable recipes with clear missing items. |

*No login, signup, or multi-role permission system is required for this POC.*

---

## 3. POC Scope Boundaries

| In Scope (Must-Have for POC) | Out of Scope (Not Needed for POC) |
| :--- | :--- |
| Curated seed dataset of **20–25 practical recipes** in SQLite | External recipe scraping or user-submitted recipes |
| Ingredient add/remove with autocomplete suggestions | User accounts, login/registration, or profiles |
| One-click **"Leftover / Use Soon"** toggle per ingredient | Exact expiry-date calendar notifications or barcode scanning |
| `localStorage` persistence for the user's current pantry list | Cloud database / multi-device sync |
| Python ranking engine (coverage, leftover bonus, missing penalty) | Machine learning personalization from user history |
| Clear split of **Available**, **Missing**, and **Optional** ingredients | Nutrition/calorie tracking or grocery delivery pricing |
| Plain-English **"Why recommended"** explanation per recipe | Social sharing, ratings, comments, or payments |
| Safe 3-tier ingredient matching (Exact → Synonym → Hugging Face `all-MiniLM-L6-v2` with fallback) | Generative LLM recipe creation (to avoid hallucinated recipes) |
| Search & filters (max cooking time, difficulty) + Recipe instruction modal | Production deployment, Docker/Kubernetes, or CI/CD pipelines |

---

## 4. User Stories & Acceptance Criteria

### US-1: Manage Pantry Ingredients
- **As a** home cook, **I want to** add and remove ingredients I have at home **so that** I get recipes tailored to my kitchen.
- **Acceptance Criteria:**
  - Typing in the input box shows matching ingredient suggestions from the database.
  - Users can add an ingredient by clicking a suggestion, pressing Enter, or clicking quick-add sample chips.
  - Users can remove any ingredient with one click.
  - The current pantry list persists across browser refreshes via `localStorage`.

### US-2: Prioritize Leftover Ingredients
- **As a** home cook, **I want to** mark certain ingredients as "Leftover / Use Soon" **so that** recipes using those items appear at the top.
- **Acceptance Criteria:**
  - Each added ingredient has a visible **"Leftover / Use Soon"** toggle badge.
  - When toggled on, recipes using that ingredient receive a ranking boost and rank higher than equal-coverage recipes that do not use leftovers.

### US-3: View Ranked & Explainable Recommendations
- **As a** home cook, **I want to** see recipes ranked by suitability along with a clear reason **so that** I trust the recommendation.
- **Acceptance Criteria:**
  - Clicking **"Find Recipes"** displays matching recipes sorted highest score first.
  - Each recipe card shows: **Match %**, **Cooking Time**, **Difficulty**, and a **"Why recommended"** line (e.g., *"75% matched • Uses leftover cooked rice • Only 1 item missing"*).
  - Recipes with zero matching ingredients are excluded.

### US-4: Inspect Available, Missing & Optional Ingredients
- **As a** home cook, **I want to** see which ingredients I have, which required ones are missing, and which are optional **so that** I know immediately if I can cook the dish.
- **Acceptance Criteria:**
  - Each recipe card visually separates **Available**, **Missing (Required)**, and **Optional** ingredients.
  - Missing *optional* ingredients do not reduce the recipe's required coverage percentage.

### US-5: Handle Ingredient Name Variations (Synonym + AI)
- **As a** home cook, **I want** the app to understand common name variations (like *capsicum* for *bell pepper*) **so that** valid matches are not missed.
- **Acceptance Criteria:**
  - Known synonyms (e.g., `capsicum` → `bell pepper`, `chilli powder` → `red chili powder`) match accurately.
  - Unknown minor variations are checked by Hugging Face (`all-MiniLM-L6-v2`) using a strict similarity threshold (`>= 0.78`) and safety guardrails.
  - When matched via synonym or AI, the UI shows the mapping transparently (e.g., `bell pepper (matched from capsicum)`).
  - If the AI model is unavailable, the core app continues functioning without errors.

### US-6: Search & Filter Recommendations
- **As a** home cook, **I want to** filter recipes by time and difficulty or search by dish name **so that** I find something that fits my schedule.
- **Acceptance Criteria:**
  - Users can filter by **Difficulty** (`All`, `Easy`, `Medium`, `Hard`) and **Max Cooking Time** (e.g., `<= 15 mins`, `<= 30 mins`, `Any`).
  - Users can filter results using a recipe title search box.

### US-7: View Cooking Instructions
- **As a** home cook, **I want to** open a recipe and read clear cooking steps **so that** I can prepare the meal.
- **Acceptance Criteria:**
  - Clicking a recipe opens a detail view/modal with title, servings, cooking time, difficulty, ingredient quantities, and step-by-step instructions.

---

## 5. UX & Single-Page Layout Requirements

To keep the POC clean and demo-friendly, the frontend uses **one main page + one modal**:

1. **Header Bar:** App title (*Smart Pantry*), short tagline, and a subtle status indicator showing `AI Matching: Active` or `Standard Mode (Fallback)`.
2. **Pantry Input Section (Top):**
   - Search/input field with autocomplete dropdown + `"Add"` button.
   - Quick-start sample button (e.g., *"Load Sample Pantry"*) for instant 1-click demos.
   - Added ingredient chips with a clickable **"Leftover"** toggle and **"×"** remove button.
   - Primary CTA button: **"Find Recipes"**.
3. **Filter Bar (Middle):**
   - Search by recipe name, Difficulty dropdown, Max Time dropdown.
4. **Recipe Results Grid (Main Area):**
   - Ranked recipe cards showing Match % badge, Leftover badge (if used), Explanation summary, Available / Missing / Optional chips, and **"View Recipe"** button.
   - Helpful empty state if no ingredients are entered or no recipes match.
5. **Recipe Detail Modal:**
   - Full ingredient list with quantities, step-by-step instructions, cooking time, difficulty, and close button.

---

## 6. Core Product Logic Summary

- **Coverage Score:** $(\text{Matched Required} / \text{Total Required}) \times 100$
- **Ranking Priority Order:**
  1. Higher required ingredient coverage
  2. Uses ingredients marked as **Leftover / Use Soon** (`+12` per leftover used)
  3. Fewer missing required ingredients (`-8` per missing item)
  4. More total ingredients utilized (`+1.5` per matched required item) & optional matches (`+3` per optional item)
- **AI Role:** Enhances unknown ingredient name matching via `all-MiniLM-L6-v2` embeddings precomputed at server startup; never overrides core logic or invents recipes.

---

## 7. POC Success Criteria (Demo Verification)

The POC will be considered complete and ready for PiOne submission when:
1. All 20–25 seed recipes load cleanly in SQLite via a single setup command.
2. Entering ingredients and toggling a leftover updates recipe rankings logically in `< 1 second`.
3. Entering a synonym/variation (e.g., `capsicum`) matches the corresponding recipe and displays the match clearly.
4. Automated backend unit & API tests pass without errors.
5. Application runs smoothly for a 3–5 minute end-to-end screen recording.

---

## 8. Risks & Mitigations

| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| `sentence-transformers` / PyTorch install is slow or heavy | Delays initial environment setup | Build & verify core Python + synonym engine first; add AI matcher in a separate iteration with automatic fallback. |
| AI matches two incompatible ingredients (e.g., *sweet potato* vs *potato*) | Confusing recommendations | Enforce high cosine threshold (`>= 0.78`), modifier guardrails, and visible `"matched from ..."` labels. |
| Too many recipes take too long to write | Delays completion | Keep seed catalog focused on **20–25 practical, everyday recipes** covering varied ingredients. |
