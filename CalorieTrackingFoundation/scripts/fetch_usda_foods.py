#!/usr/bin/env python3
"""
Fetch food nutrition data from USDA FoodData Central API
and save to markdown format for training data preparation.
"""

import requests
import json
import os
from pathlib import Path

# USDA FoodData Central API
API_BASE_URL = "https://api.nal.usda.gov/fdc/v1"

# Common food categories to fetch
FOOD_QUERIES = [
    # Proteins
    "chicken breast", "ground beef", "salmon", "eggs", "tofu", "turkey",
    "bacon", "steak", "shrimp", "tuna",
    # Carbs
    "white rice", "brown rice", "pasta", "bread", "oatmeal", "potato",
    "sweet potato", "quinoa", "tortilla", "bagel",
    # Vegetables
    "broccoli", "spinach", "carrots", "tomato", "lettuce", "onion",
    "bell pepper", "cucumber", "zucchini", "mushrooms",
    # Fruits
    "apple", "banana", "orange", "strawberries", "blueberries", "grapes",
    "avocado", "mango", "watermelon", "peach",
    # Dairy
    "milk", "cheese", "yogurt", "butter", "cream cheese", "sour cream",
    "cottage cheese", "mozzarella", "cheddar cheese", "greek yogurt",
    # Fast food / restaurant items
    "hamburger", "pizza", "french fries", "burrito", "taco", "sandwich",
    "fried chicken", "hot dog", "nachos", "chicken nuggets",
    # Snacks
    "chips", "popcorn", "crackers", "pretzels", "granola bar", "cookies",
    "ice cream", "chocolate", "peanut butter", "almonds",
    # Beverages
    "orange juice", "coffee", "soda", "beer", "wine", "smoothie",
    # Condiments
    "ketchup", "mayonnaise", "mustard", "salsa", "ranch dressing",
]


def fetch_foods(api_key: str, query: str, page_size: int = 5) -> list:
    """Search for foods matching a query."""
    url = f"{API_BASE_URL}/foods/search"
    params = {
        "api_key": api_key,
        "query": query,
        "pageSize": page_size,
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("foods", [])
    except requests.RequestException as e:
        print(f"Error fetching '{query}': {e}")
        return []


def extract_nutrients(food: dict) -> dict:
    """Extract key nutrients from a food item."""
    nutrients = {}
    nutrient_map = {
        "Energy": "calories",
        "Protein": "protein_g",
        "Total lipid (fat)": "fat_g",
        "Carbohydrate, by difference": "carbs_g",
        "Fiber, total dietary": "fiber_g",
        "Sugars, total including NLEA": "sugar_g",
        "Sodium, Na": "sodium_mg",
    }

    for nutrient in food.get("foodNutrients", []):
        name = nutrient.get("nutrientName", "")
        for key, mapped_name in nutrient_map.items():
            if key in name:
                nutrients[mapped_name] = nutrient.get("value", 0)
                break

    return nutrients


def format_food_entry(food: dict) -> dict:
    """Format a single food entry with relevant info."""
    nutrients = extract_nutrients(food)

    return {
        "name": food.get("description", "Unknown"),
        "fdc_id": food.get("fdcId"),
        "data_type": food.get("dataType", "Unknown"),
        "brand": food.get("brandOwner", ""),
        "serving_size": food.get("servingSize"),
        "serving_unit": food.get("servingSizeUnit", "g"),
        "calories": nutrients.get("calories", 0),
        "protein_g": nutrients.get("protein_g", 0),
        "fat_g": nutrients.get("fat_g", 0),
        "carbs_g": nutrients.get("carbs_g", 0),
        "fiber_g": nutrients.get("fiber_g", 0),
        "sugar_g": nutrients.get("sugar_g", 0),
        "sodium_mg": nutrients.get("sodium_mg", 0),
    }


def generate_markdown(foods_by_category: dict, output_path: str):
    """Generate a markdown file with all food data."""
    lines = [
        "# USDA Food Nutrition Database",
        "",
        "This file contains nutrition data pulled from the USDA FoodData Central API.",
        "Data is organized by food category for easy reference during training data creation.",
        "",
        "**Note:** Calorie values are per 100g unless otherwise specified.",
        "",
        "---",
        "",
    ]

    for category, foods in foods_by_category.items():
        lines.append(f"## {category}")
        lines.append("")

        # Create table header
        lines.append("| Food | Calories | Protein (g) | Fat (g) | Carbs (g) | Fiber (g) | Serving |")
        lines.append("|------|----------|-------------|---------|-----------|-----------|---------|")

        for food in foods:
            serving = f"{food['serving_size']} {food['serving_unit']}" if food['serving_size'] else "100g"
            brand_suffix = f" ({food['brand'][:20]})" if food['brand'] else ""
            name = food['name'][:40] + brand_suffix

            lines.append(
                f"| {name} | {food['calories']:.0f} | {food['protein_g']:.1f} | "
                f"{food['fat_g']:.1f} | {food['carbs_g']:.1f} | {food['fiber_g']:.1f} | {serving} |"
            )

        lines.append("")

    # Write to file
    with open(output_path, "w") as f:
        f.write("\n".join(lines))

    print(f"Markdown file saved to: {output_path}")


def save_json(foods_by_category: dict, output_path: str):
    """Save raw data as JSON for later processing."""
    with open(output_path, "w") as f:
        json.dump(foods_by_category, f, indent=2)
    print(f"JSON file saved to: {output_path}")


def main():
    # API key for USDA FoodData Central
    api_key = os.environ.get("USDA_API_KEY", "bwISus2wyfSoilKsWNXwB2zdJxbqmwI947lqzWFk")

    # Organize queries by category
    categories = {
        "Proteins": FOOD_QUERIES[:10],
        "Carbohydrates": FOOD_QUERIES[10:20],
        "Vegetables": FOOD_QUERIES[20:30],
        "Fruits": FOOD_QUERIES[30:40],
        "Dairy": FOOD_QUERIES[40:50],
        "Fast Food & Restaurant": FOOD_QUERIES[50:60],
        "Snacks": FOOD_QUERIES[60:70],
        "Beverages": FOOD_QUERIES[70:76],
        "Condiments": FOOD_QUERIES[76:],
    }

    foods_by_category = {}

    print("Fetching food data from USDA FoodData Central...")
    print("-" * 50)

    for category, queries in categories.items():
        print(f"\nFetching {category}...")
        foods_by_category[category] = []

        for query in queries:
            results = fetch_foods(api_key, query, page_size=3)
            if results:
                # Take the best match (first result)
                best_match = format_food_entry(results[0])
                foods_by_category[category].append(best_match)
                print(f"  + {query}: {best_match['calories']:.0f} cal")
            else:
                print(f"  - {query}: No results")

    # Output paths
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)

    md_path = data_dir / "usda_foods.md"
    json_path = data_dir / "usda_foods.json"

    # Generate outputs
    generate_markdown(foods_by_category, str(md_path))
    save_json(foods_by_category, str(json_path))

    print("\n" + "=" * 50)
    print("Done! Files created:")
    print(f"  - {md_path} (human-readable)")
    print(f"  - {json_path} (for processing)")


if __name__ == "__main__":
    main()
