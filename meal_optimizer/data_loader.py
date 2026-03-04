import json
from pathlib import Path
from dataclasses import dataclass


DATA_DIR = Path(__file__).parent.parent / "data"


@dataclass
class Recipe:
    id: str
    name: str
    meal_types: list[str]
    cook_time_min: int
    cost_usd: float
    ingredients: list[str]
    calories: float
    protein: float
    fat: float
    carbs: float


def load_recipes() -> list[Recipe]:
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
            cook_time_min=r["cook_time_min"],
            cost_usd=r["cost_usd"],
            ingredients=r["ingredients"],
            calories=n["calories"],
            protein=n["protein"],
            fat=n["fat"],
            carbs=n["carbs"],
        ))
    return recipes


def recipes_for_meal(recipes: list[Recipe], meal_type: str) -> list[Recipe]:
    return [r for r in recipes if meal_type in r.meal_types]
