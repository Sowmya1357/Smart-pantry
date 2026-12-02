from django.core.management.base import BaseCommand
from django.db import transaction
from recipes.models import Ingredient, IngredientSynonym, Recipe, RecipeIngredient


INGREDIENTS = {
    # Vegetables & Herbs
    "onion": "vegetable",
    "tomato": "vegetable",
    "potato": "vegetable",
    "boiled potato": "vegetable",
    "bell pepper": "vegetable",
    "garlic": "vegetable",
    "ginger": "vegetable",
    "green chili": "vegetable",
    "spinach": "vegetable",
    "carrot": "vegetable",
    "green peas": "vegetable",
    "cucumber": "vegetable",
    "cabbage": "vegetable",
    "mushroom": "vegetable",
    "sweet corn": "vegetable",
    "lemon": "fruit",
    "banana": "fruit",
    "cilantro": "vegetable",
    "green onion": "vegetable",
    "curry leaves": "vegetable",
    # Grains & Pantry Staples
    "cooked rice": "grain",
    "raw rice": "grain",
    "flattened rice": "grain",
    "bread": "grain",
    "pasta": "grain",
    "oats": "grain",
    "semolina": "grain",
    "all-purpose flour": "grain",
    "chapati": "grain",
    # Proteins
    "egg": "protein",
    "paneer": "protein",
    "chickpeas": "protein",
    "yellow lentils": "protein",
    "peanut": "protein",
    # Dairy
    "milk": "dairy",
    "yogurt": "dairy",
    "butter": "dairy",
    "cheese": "dairy",
    # Spices & Condiments
    "cooking oil": "pantry",
    "salt": "spice",
    "black pepper": "spice",
    "turmeric": "spice",
    "red chili powder": "spice",
    "cumin seeds": "spice",
    "mustard seeds": "spice",
    "garam masala": "spice",
    "oregano": "spice",
    "soy sauce": "pantry",
    "tomato ketchup": "pantry",
    "sugar": "pantry",
    "honey": "pantry",
}


SYNONYMS = {
    "capsicum": "bell pepper",
    "green pepper": "bell pepper",
    "red bell pepper": "bell pepper",
    "shimla mirch": "bell pepper",
    "chilli powder": "red chili powder",
    "chili powder": "red chili powder",
    "lal mirch": "red chili powder",
    "curd": "yogurt",
    "dahi": "yogurt",
    "coriander": "cilantro",
    "coriander leaves": "cilantro",
    "dhania": "cilantro",
    "spring onion": "green onion",
    "scallion": "green onion",
    "leftover rice": "cooked rice",
    "steamed rice": "cooked rice",
    "white rice": "cooked rice",
    "boiled rice": "cooked rice",
    "plain rice": "cooked rice",
    "cooked potato": "boiled potato",
    "boiled egg": "egg",
    "haldi": "turmeric",
    "turmeric powder": "turmeric",
    "jeera": "cumin seeds",
    "cumin": "cumin seeds",
    "rai": "mustard seeds",
    "poha": "flattened rice",
    "beaten rice": "flattened rice",
    "sooji": "semolina",
    "rava": "semolina",
    "maida": "all-purpose flour",
    "plain flour": "all-purpose flour",
    "roti": "chapati",
    "leftover roti": "chapati",
    "cottage cheese": "paneer",
    "chana": "chickpeas",
    "garbanzo beans": "chickpeas",
    "toor dal": "yellow lentils",
    "moong dal": "yellow lentils",
    "dal": "yellow lentils",
    "oil": "cooking oil",
    "vegetable oil": "cooking oil",
    "green chilli": "green chili",
    "bread slice": "bread",
    "white bread": "bread",
    "brown bread": "bread",
    "peanuts": "peanut",
    "corn": "sweet corn",
    "peas": "green peas",
}


RECIPES = [
    {
        "title": "Quick Garlic Pepper Fried Rice",
        "description": "Fast stir-fried rice ideal for rescuing leftover cooked rice and crunchy peppers.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat cooking oil in a wok or wide pan on high heat.\n"
            "2. Add chopped garlic and sauté for 30 seconds until fragrant.\n"
            "3. Toss in diced bell pepper and onion; stir-fry for 2 minutes.\n"
            "4. Add cooked rice, soy sauce, salt, and black pepper.\n"
            "5. Toss well for 3–4 minutes and garnish with green onion."
        ),
        "ingredients": [
            ("cooked rice", "2 cups", False),
            ("bell pepper", "1 medium", False),
            ("garlic", "3 cloves", False),
            ("soy sauce", "1 tbsp", False),
            ("cooking oil", "1 tbsp", False),
            ("onion", "1 small", True),
            ("green onion", "2 tbsp", True),
            ("black pepper", "1/2 tsp", True),
        ],
    },
    {
        "title": "Simple Egg Fried Rice",
        "description": "Classic 15-minute fried rice using leftover rice, eggs, and pantry staples.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat oil in a pan and scramble beaten eggs with a pinch of salt; set aside.\n"
            "2. Sauté chopped onion and garlic for 2 minutes.\n"
            "3. Add cooked rice and soy sauce; stir-fry on medium-high heat for 3 minutes.\n"
            "4. Fold the scrambled eggs back in and garnish with green onion."
        ),
        "ingredients": [
            ("cooked rice", "2 cups", False),
            ("egg", "2 large", False),
            ("onion", "1 small", False),
            ("soy sauce", "1 tbsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("garlic", "2 cloves", True),
            ("green onion", "2 tbsp", True),
            ("salt", "to taste", True),
        ],
    },
    {
        "title": "Curd Rice (Comfort Leftover Rice Bowl)",
        "description": "Soothing South Indian yogurt rice tempered with mustard seeds and curry leaves.",
        "cooking_time_mins": 10,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Mash cooked rice slightly in a bowl and mix smoothly with yogurt and salt.\n"
            "2. Heat 1 tsp oil in a small pan; pop mustard seeds and add curry leaves and green chili.\n"
            "3. Pour the tempering over the yogurt rice, stir well, and garnish with cilantro."
        ),
        "ingredients": [
            ("cooked rice", "1.5 cups", False),
            ("yogurt", "1 cup", False),
            ("mustard seeds", "1/2 tsp", False),
            ("salt", "to taste", False),
            ("cooking oil", "1 tsp", False),
            ("curry leaves", "6 leaves", True),
            ("green chili", "1 small", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
    {
        "title": "Lemon Turmeric Rice",
        "description": "Bright, tangy tempered rice ready in 12 minutes using leftover rice.",
        "cooking_time_mins": 12,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat oil in a pan; crackle mustard seeds and roast peanuts until golden.\n"
            "2. Add green chili, curry leaves, and turmeric powder on low heat.\n"
            "3. Fold in cooked rice and salt; mix gently for 2 minutes.\n"
            "4. Turn off heat, squeeze fresh lemon juice, and garnish with cilantro."
        ),
        "ingredients": [
            ("cooked rice", "2 cups", False),
            ("lemon", "1 whole", False),
            ("turmeric", "1/2 tsp", False),
            ("mustard seeds", "1/2 tsp", False),
            ("cooking oil", "1 tbsp", False),
            ("peanut", "2 tbsp", True),
            ("curry leaves", "6 leaves", True),
            ("green chili", "1 small", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
    {
        "title": "Spicy Bread Upma",
        "description": "Crispy Indian-style sautéed bread cubes ideal for using leftover bread slices.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Cut bread slices into bite-sized cubes.\n"
            "2. Heat oil; add mustard seeds, chopped onion, and green chili and sauté until soft.\n"
            "3. Add chopped tomato, turmeric, red chili powder, and salt; cook until mushy.\n"
            "4. Toss in the bread cubes for 2–3 minutes until crisp and coated; top with cilantro."
        ),
        "ingredients": [
            ("bread", "5 slices", False),
            ("onion", "1 medium", False),
            ("tomato", "1 medium", False),
            ("turmeric", "1/4 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("mustard seeds", "1/2 tsp", True),
            ("red chili powder", "1/2 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Cheesy Veg Bread Toast",
        "description": "Crunchy pan-toasted bread topped with bell pepper, onion, and melted cheese.",
        "cooking_time_mins": 10,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Mix finely chopped bell pepper, onion, sweet corn, oregano, and black pepper.\n"
            "2. Spread butter on bread slices, pile on the veggies, and top with grated cheese.\n"
            "3. Toast on a covered pan over low heat for 4–5 minutes until cheese melts."
        ),
        "ingredients": [
            ("bread", "4 slices", False),
            ("cheese", "1/2 cup", False),
            ("bell pepper", "1/2 medium", False),
            ("butter", "1 tbsp", False),
            ("onion", "1 small", True),
            ("sweet corn", "2 tbsp", True),
            ("oregano", "1/2 tsp", True),
            ("black pepper", "1/4 tsp", True),
        ],
    },
    {
        "title": "Masala Omelette",
        "description": "Fluffy spiced Indian omelette with onion, tomato, and green chili.",
        "cooking_time_mins": 10,
        "difficulty": "Easy",
        "servings": 1,
        "instructions": (
            "1. Whisk eggs with finely chopped onion, tomato, green chili, turmeric, and salt.\n"
            "2. Heat oil or butter in a skillet and pour the egg mixture.\n"
            "3. Cook 2 minutes per side until golden; garnish with cilantro."
        ),
        "ingredients": [
            ("egg", "2 large", False),
            ("onion", "1/2 small", False),
            ("tomato", "1/2 small", False),
            ("salt", "to taste", False),
            ("cooking oil", "1 tbsp", False),
            ("green chili", "1 small", True),
            ("turmeric", "1/4 tsp", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
    {
        "title": "Spinach & Cheese Omelette",
        "description": "Protein-rich breakfast omelette using fresh spinach leaves and cheese.",
        "cooking_time_mins": 10,
        "difficulty": "Easy",
        "servings": 1,
        "instructions": (
            "1. Sauté chopped spinach and garlic in butter for 1–2 minutes until wilted.\n"
            "2. Pour beaten eggs seasoned with salt and black pepper over the spinach.\n"
            "3. Sprinkle cheese on one half, fold, and cook until set."
        ),
        "ingredients": [
            ("egg", "2 large", False),
            ("spinach", "1 cup", False),
            ("cheese", "1/4 cup", False),
            ("butter", "1 tsp", False),
            ("garlic", "1 clove", True),
            ("black pepper", "1/4 tsp", True),
        ],
    },
    {
        "title": "Egg Bhurji (Spiced Scrambled Eggs)",
        "description": "Savory spiced scrambled eggs cooked with onion, tomato, and warm spices.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat oil and sauté chopped onion, ginger, and green chili for 3 minutes.\n"
            "2. Add chopped tomato, turmeric, red chili powder, and salt; cook until soft.\n"
            "3. Pour in beaten eggs and stir continuously until softly scrambled.\n"
            "4. Finish with garam masala and cilantro."
        ),
        "ingredients": [
            ("egg", "3 large", False),
            ("onion", "1 medium", False),
            ("tomato", "1 medium", False),
            ("turmeric", "1/4 tsp", False),
            ("red chili powder", "1/2 tsp", False),
            ("cooking oil", "1 tbsp", False),
            ("green chili", "1 small", True),
            ("garam masala", "1/4 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Kanda Poha (Flattened Rice Breakfast)",
        "description": "Light, flavorful flattened rice cooked with onions, peanuts, and lemon.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Rinse flattened rice in water and drain so it softens without getting mushy.\n"
            "2. Heat oil; pop mustard seeds and roast peanuts.\n"
            "3. Sauté onion, green chili, and curry leaves; add turmeric and salt.\n"
            "4. Fold in softened poha, steam covered for 2 minutes, and finish with lemon and cilantro."
        ),
        "ingredients": [
            ("flattened rice", "1.5 cups", False),
            ("onion", "1 medium", False),
            ("turmeric", "1/2 tsp", False),
            ("mustard seeds", "1/2 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("peanut", "2 tbsp", True),
            ("green chili", "1 small", True),
            ("lemon", "1/2 whole", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Aloo Matar (Potato & Peas Curry)",
        "description": "Comforting everyday curry with potatoes, green peas, and spiced tomato gravy.",
        "cooking_time_mins": 25,
        "difficulty": "Medium",
        "servings": 3,
        "instructions": (
            "1. Heat oil; add cumin seeds, chopped onion, ginger, and garlic.\n"
            "2. Add chopped tomato, turmeric, red chili powder, and salt; cook until oil separates.\n"
            "3. Add diced potato, green peas, and 1 cup water; simmer covered for 12–15 minutes.\n"
            "4. Stir in garam masala and garnish with cilantro."
        ),
        "ingredients": [
            ("potato", "2 medium", False),
            ("green peas", "1/2 cup", False),
            ("onion", "1 medium", False),
            ("tomato", "2 medium", False),
            ("turmeric", "1/2 tsp", False),
            ("red chili powder", "1/2 tsp", False),
            ("cumin seeds", "1 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("ginger", "1 tsp", True),
            ("garlic", "2 cloves", True),
            ("garam masala", "1/2 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Jeera Aloo (Quick Cumin Potatoes)",
        "description": "Fast 15-minute spiced pan-roasted potatoes using leftover boiled potatoes.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Cube boiled potatoes.\n"
            "2. Heat oil and crackle cumin seeds on medium heat.\n"
            "3. Toss in boiled potatoes, turmeric, red chili powder, and salt; roast 5–6 minutes.\n"
            "4. Finish with lemon juice and chopped cilantro."
        ),
        "ingredients": [
            ("boiled potato", "3 medium", False),
            ("cumin seeds", "1 tsp", False),
            ("turmeric", "1/4 tsp", False),
            ("salt", "to taste", False),
            ("cooking oil", "1.5 tbsp", False),
            ("red chili powder", "1/2 tsp", True),
            ("lemon", "1/2 whole", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Crispy Masala Chapati Triangles",
        "description": "Zero-waste crispy snack made by tossing leftover chapatis with spices and veggies.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Cut leftover chapatis into bite-sized triangles or strips.\n"
            "2. Heat oil in a pan; sauté chopped onion, bell pepper, and tomato.\n"
            "3. Add turmeric, red chili powder, tomato ketchup, and salt.\n"
            "4. Toss in the chapati pieces for 3–4 minutes until lightly crisp."
        ),
        "ingredients": [
            ("chapati", "3 pieces", False),
            ("onion", "1 small", False),
            ("tomato", "1 small", False),
            ("cooking oil", "1 tbsp", False),
            ("bell pepper", "1/2 small", True),
            ("tomato ketchup", "1 tbsp", True),
            ("red chili powder", "1/2 tsp", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
    {
        "title": "Paneer Capsicum Stir-Fry",
        "description": "Colorful, protein-packed paneer and bell pepper stir-fry in aromatic spices.",
        "cooking_time_mins": 20,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat oil; crackle cumin seeds and sauté sliced onion, garlic, and ginger.\n"
            "2. Add diced bell pepper and cook 3 minutes so it stays slightly crisp.\n"
            "3. Add tomato, turmeric, red chili powder, and cubed paneer.\n"
            "4. Toss gently for 3–4 minutes with garam masala and cilantro."
        ),
        "ingredients": [
            ("paneer", "200 g", False),
            ("bell pepper", "1 large", False),
            ("onion", "1 medium", False),
            ("tomato", "1 medium", False),
            ("turmeric", "1/4 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("cumin seeds", "1/2 tsp", True),
            ("red chili powder", "1/2 tsp", True),
            ("garam masala", "1/2 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Palak Paneer (Spinach & Paneer Curry)",
        "description": "Creamy homestyle spinach gravy simmered with soft paneer cubes.",
        "cooking_time_mins": 30,
        "difficulty": "Medium",
        "servings": 3,
        "instructions": (
            "1. Blanch spinach leaves in boiling water for 2 minutes, then blend into a smooth puree.\n"
            "2. Heat butter/oil; sauté cumin seeds, chopped onion, garlic, ginger, and tomato.\n"
            "3. Stir in turmeric, red chili powder, and spinach puree; simmer for 5 minutes.\n"
            "4. Add paneer cubes and garam masala; cook 3 more minutes."
        ),
        "ingredients": [
            ("spinach", "3 cups", False),
            ("paneer", "200 g", False),
            ("onion", "1 medium", False),
            ("tomato", "1 medium", False),
            ("garlic", "3 cloves", False),
            ("butter", "1 tbsp", False),
            ("cumin seeds", "1/2 tsp", True),
            ("ginger", "1 tsp", True),
            ("garam masala", "1/2 tsp", True),
        ],
    },
    {
        "title": "Creamy Garlic Mushroom Pasta",
        "description": "Rich 20-minute weeknight pasta tossed with garlic mushrooms and milk-cheese sauce.",
        "cooking_time_mins": 20,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Boil pasta in salted water until al dente; reserve 1/4 cup pasta water.\n"
            "2. Sauté sliced mushrooms and minced garlic in butter until browned.\n"
            "3. Pour in milk and grated cheese; stir until smooth and slightly thickened.\n"
            "4. Toss in cooked pasta, black pepper, and oregano."
        ),
        "ingredients": [
            ("pasta", "1.5 cups", False),
            ("mushroom", "1 cup", False),
            ("garlic", "3 cloves", False),
            ("milk", "3/4 cup", False),
            ("butter", "1.5 tbsp", False),
            ("cheese", "1/3 cup", True),
            ("black pepper", "1/2 tsp", True),
            ("oregano", "1/2 tsp", True),
        ],
    },
    {
        "title": "Quick Tomato Basil-Style Red Pasta",
        "description": "Simple tangy tomato-garlic pasta made with pantry veggies.",
        "cooking_time_mins": 20,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Boil pasta in salted water and drain.\n"
            "2. Sauté chopped garlic, onion, and bell pepper in cooking oil.\n"
            "3. Add finely chopped tomatoes, salt, black pepper, and oregano; simmer 6 minutes.\n"
            "4. Toss pasta into the sauce and top with cheese if available."
        ),
        "ingredients": [
            ("pasta", "1.5 cups", False),
            ("tomato", "3 medium", False),
            ("garlic", "3 cloves", False),
            ("onion", "1 small", False),
            ("cooking oil", "1 tbsp", False),
            ("bell pepper", "1/2 medium", True),
            ("oregano", "1/2 tsp", True),
            ("cheese", "1/4 cup", True),
        ],
    },
    {
        "title": "Vegetable Pulao",
        "description": "Fragrant one-pot rice cooked with mixed carrots, peas, bell pepper, and spices.",
        "cooking_time_mins": 30,
        "difficulty": "Medium",
        "servings": 3,
        "instructions": (
            "1. Rinse raw rice and soak for 15 minutes.\n"
            "2. Heat oil or butter; crackle cumin seeds and sauté sliced onion, ginger, and garlic.\n"
            "3. Add diced carrot, green peas, bell pepper, turmeric, and garam masala.\n"
            "4. Stir in drained rice, salt, and 2 cups water; cook covered 12 minutes until fluffy."
        ),
        "ingredients": [
            ("raw rice", "1 cup", False),
            ("onion", "1 medium", False),
            ("carrot", "1 medium", False),
            ("green peas", "1/2 cup", False),
            ("cumin seeds", "1 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("bell pepper", "1/2 medium", True),
            ("garam masala", "1/2 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Simple Dal Tadka (Yellow Lentils)",
        "description": "Hearty protein-rich yellow lentils tempered with cumin, garlic, and tomato.",
        "cooking_time_mins": 30,
        "difficulty": "Medium",
        "servings": 3,
        "instructions": (
            "1. Boil yellow lentils with turmeric, salt, and water until soft.\n"
            "2. In a small pan, heat butter or oil; crackle cumin seeds and sauté garlic and onion.\n"
            "3. Add chopped tomato and red chili powder; cook 3 minutes and pour over the dal.\n"
            "4. Garnish with chopped cilantro."
        ),
        "ingredients": [
            ("yellow lentils", "1 cup", False),
            ("tomato", "1 medium", False),
            ("onion", "1 small", False),
            ("garlic", "3 cloves", False),
            ("turmeric", "1/2 tsp", False),
            ("cumin seeds", "1 tsp", False),
            ("cooking oil", "1 tbsp", False),
            ("red chili powder", "1/2 tsp", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Quick Chana Masala (Chickpea Curry)",
        "description": "Flavorful chickpea curry cooked in a spiced onion-tomato base.",
        "cooking_time_mins": 25,
        "difficulty": "Medium",
        "servings": 3,
        "instructions": (
            "1. Heat oil; crackle cumin seeds and sauté onion, ginger, and garlic.\n"
            "2. Add chopped tomatoes, turmeric, red chili powder, and salt; cook into a thick masala.\n"
            "3. Add cooked chickpeas and 1/2 cup water; simmer 10 minutes.\n"
            "4. Stir in garam masala, lemon juice, and cilantro."
        ),
        "ingredients": [
            ("chickpeas", "1.5 cups", False),
            ("onion", "1 medium", False),
            ("tomato", "2 medium", False),
            ("cumin seeds", "1 tsp", False),
            ("turmeric", "1/4 tsp", False),
            ("red chili powder", "1/2 tsp", False),
            ("cooking oil", "1.5 tbsp", False),
            ("garam masala", "1/2 tsp", True),
            ("lemon", "1/2 whole", True),
            ("cilantro", "2 tbsp", True),
        ],
    },
    {
        "title": "Crunchy Cabbage & Carrot Stir-Fry",
        "description": "Light, 15-minute veggie stir-fry great as a side dish or wrap filling.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Heat oil in a wide pan and sauté garlic and green chili.\n"
            "2. Add shredded cabbage, grated carrot, and sliced bell pepper.\n"
            "3. Stir-fry on high heat for 4–5 minutes with soy sauce, salt, and black pepper."
        ),
        "ingredients": [
            ("cabbage", "2 cups", False),
            ("carrot", "1 medium", False),
            ("garlic", "2 cloves", False),
            ("cooking oil", "1 tbsp", False),
            ("bell pepper", "1/2 medium", True),
            ("soy sauce", "1 tbsp", True),
            ("black pepper", "1/4 tsp", True),
        ],
    },
    {
        "title": "Banana Oat Pancakes",
        "description": "Healthy 15-minute breakfast pancakes rescuing overripe bananas.",
        "cooking_time_mins": 15,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Mash ripe banana in a bowl until smooth.\n"
            "2. Whisk in egg, milk, oats, and a pinch of salt until combined.\n"
            "3. Cook spoonfuls on a buttered pan for 2 minutes per side; drizzle with honey."
        ),
        "ingredients": [
            ("banana", "2 ripe", False),
            ("oats", "1 cup", False),
            ("milk", "1/2 cup", False),
            ("egg", "1 large", False),
            ("butter", "1 tsp", True),
            ("honey", "1 tbsp", True),
        ],
    },
    {
        "title": "Savory Vegetable Oats",
        "description": "Warm, wholesome 12-minute oats cooked with onion, tomato, carrot, and peas.",
        "cooking_time_mins": 12,
        "difficulty": "Easy",
        "servings": 1,
        "instructions": (
            "1. Heat 1 tsp oil; sauté cumin seeds, onion, carrot, and green peas for 2 minutes.\n"
            "2. Add tomato, turmeric, and salt; cook until soft.\n"
            "3. Stir in oats and 1.5 cups water; simmer 4–5 minutes until creamy.\n"
            "4. Garnish with cilantro."
        ),
        "ingredients": [
            ("oats", "1/2 cup", False),
            ("onion", "1/2 small", False),
            ("tomato", "1/2 small", False),
            ("turmeric", "1/4 tsp", False),
            ("cooking oil", "1 tsp", False),
            ("carrot", "1/2 small", True),
            ("green peas", "2 tbsp", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
    {
        "title": "Refreshing Cucumber Corn Yogurt Salad",
        "description": "No-cook 10-minute chilled salad combining yogurt, cucumber, and sweet corn.",
        "cooking_time_mins": 10,
        "difficulty": "Easy",
        "servings": 2,
        "instructions": (
            "1. Whisk yogurt with salt, black pepper, and a squeeze of lemon.\n"
            "2. Fold in diced cucumber, sweet corn, and chopped tomato.\n"
            "3. Garnish with fresh cilantro and serve chilled."
        ),
        "ingredients": [
            ("yogurt", "1 cup", False),
            ("cucumber", "1 medium", False),
            ("sweet corn", "1/2 cup", False),
            ("salt", "to taste", False),
            ("tomato", "1 small", True),
            ("black pepper", "1/4 tsp", True),
            ("lemon", "1/2 whole", True),
            ("cilantro", "1 tbsp", True),
        ],
    },
]


class Command(BaseCommand):
    help = "Seed curated recipes, ingredients, and synonyms for Smart Pantry POC."

    @transaction.atomic
    def handle(self, *args, **options):
        ingredient_objs = {}
        for name, category in INGREDIENTS.items():
            obj, _ = Ingredient.objects.update_or_create(
                name=name.strip().lower(),
                defaults={"category": category},
            )
            ingredient_objs[obj.name] = obj

        synonym_count = 0
        for alias, canonical_name in SYNONYMS.items():
            canonical = ingredient_objs[canonical_name.strip().lower()]
            IngredientSynonym.objects.update_or_create(
                alias=alias.strip().lower(),
                defaults={"ingredient": canonical},
            )
            synonym_count += 1

        for recipe_data in RECIPES:
            recipe, _ = Recipe.objects.update_or_create(
                title=recipe_data["title"],
                defaults={
                    "description": recipe_data["description"],
                    "instructions": recipe_data["instructions"],
                    "cooking_time_mins": recipe_data["cooking_time_mins"],
                    "difficulty": recipe_data["difficulty"],
                    "servings": recipe_data["servings"],
                },
            )

            # Reset ingredients cleanly so re-running seed_data stays exact and idempotent.
            RecipeIngredient.objects.filter(recipe=recipe).delete()
            for ing_name, quantity, is_optional in recipe_data["ingredients"]:
                canonical = ingredient_objs[ing_name.strip().lower()]
                RecipeIngredient.objects.create(
                    recipe=recipe,
                    ingredient=canonical,
                    quantity=quantity,
                    is_optional=is_optional,
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(ingredient_objs)} ingredients, {synonym_count} synonyms, "
                f"and {len(RECIPES)} recipes."
            )
        )
