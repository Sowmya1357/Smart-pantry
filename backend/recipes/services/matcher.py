"""
Ingredient matching service (Tier 1 exact, Tier 2 synonym, Tier 3 optional Hugging Face AI).
Full implementation will be added in WBS 2.4 and WBS 4.1-4.2.
"""


def get_ai_mode() -> str:
    """Return 'active' when Hugging Face model is loaded, else 'fallback'."""
    return "fallback"
