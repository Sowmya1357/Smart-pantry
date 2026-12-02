const CATEGORIES = {
  rice: {
    src: "/images/rice-bowl.svg",
    label: "Rice & Grains",
  },
  curry: {
    src: "/images/curry-paneer.svg",
    label: "Curry & Stir-Fry",
  },
  pasta: {
    src: "/images/pasta-dish.svg",
    label: "Pasta",
  },
  egg: {
    src: "/images/egg-breakfast.svg",
    label: "Eggs & Breakfast",
  },
  snack: {
    src: "/images/snacks-salad.svg",
    label: "Quick Bites & Bowls",
  },
};

export function getRecipeVisual(title = "") {
  const t = title.toLowerCase();
  if (t.includes("pasta")) return CATEGORIES.pasta;
  if (t.includes("omelette") || t.includes("bhurji") || t.includes("pancake")) {
    return CATEGORIES.egg;
  }
  if (t.includes("rice") || t.includes("pulao") || t.includes("poha")) {
    return CATEGORIES.rice;
  }
  if (
    t.includes("paneer") ||
    t.includes("aloo") ||
    t.includes("dal") ||
    t.includes("chana") ||
    t.includes("stir-fry")
  ) {
    return CATEGORIES.curry;
  }
  return CATEGORIES.snack;
}
