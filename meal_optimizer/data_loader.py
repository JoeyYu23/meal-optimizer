import json
from pathlib import Path
from dataclasses import dataclass


DATA_DIR = Path(__file__).parent.parent / "data"


@dataclass
class Recipe:
    id: str
    name: str
    meal_types: list[str]
    cuisine: str  # "chinese", "western", "universal"
    cook_time_min: int
    cost_usd: float
    ingredients: list[str]
    calories: float
    protein: float
    fat: float
    carbs: float


def load_recipes() -> list[Recipe]:
    """Load all recipes from data/recipes.json.

    Returns:
        List of Recipe dataclass instances.
    """
    path = DATA_DIR / "recipes.json"
    with open(path) as f:
        data = json.load(f)
    recipes = []
    for r in data["recipes"]:
        n = r["nutrition"]
        recipes.append(Recipe(
            id=r["id"],
            name=r["name"],
            meal_types=r["meal_types"],
            cuisine=r.get("cuisine", "chinese"),
            cook_time_min=r["cook_time_min"],
            cost_usd=r["cost_usd"],
            ingredients=r.get("ingredients", []),
            calories=n["calories"],
            protein=n["protein"],
            fat=n["fat"],
            carbs=n["carbs"],
        ))
    return recipes


def recipes_for_meal(recipes: list[Recipe], meal_type: str) -> list[Recipe]:
    """Filter recipes by meal type.

    Args:
        recipes: Full recipe list.
        meal_type: One of "breakfast", "lunch", "dinner", "snack", "side".

    Returns:
        Recipes matching the given meal type.
    """
    return [r for r in recipes if meal_type in r.meal_types]


def filter_by_cuisine(recipes: list[Recipe], cuisines: list[str]) -> list[Recipe]:
    """Filter recipes to only those whose cuisine is in the given list.

    Args:
        recipes: Full recipe list.
        cuisines: Allowed cuisine values, e.g. ["chinese", "universal"].

    Returns:
        Recipes whose cuisine field is contained in cuisines.
    """
    return [r for r in recipes if r.cuisine in cuisines]
