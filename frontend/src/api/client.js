const API_BASE_URL = "http://127.0.0.1:8000/api";

async function handleResponse(response) {
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const errData = await response.json();
      message = errData.detail || JSON.stringify(errData);
    } catch {
      // keep generic status message
    }
    throw new Error(message);
  }
  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/health/`);
  return handleResponse(response);
}

export async function fetchIngredients(query = "") {
  const url = query
    ? `${API_BASE_URL}/ingredients/?q=${encodeURIComponent(query)}`
    : `${API_BASE_URL}/ingredients/`;
  const response = await fetch(url);
  return handleResponse(response);
}

export async function fetchRecommendations(ingredients, filters = {}) {
  const payload = {
    ingredients,
    filters: {
      search: filters.search || "",
      difficulty: filters.difficulty || "",
      max_time: filters.maxTime ? Number(filters.maxTime) : null,
    },
  };

  const response = await fetch(`${API_BASE_URL}/recommendations/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(response);
}

export async function fetchRecipeDetail(recipeId) {
  const response = await fetch(`${API_BASE_URL}/recipes/${recipeId}/`);
  return handleResponse(response);
}
