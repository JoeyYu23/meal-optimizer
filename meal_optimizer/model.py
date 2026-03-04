"""
Meal plan optimizer using Integer Linear Programming (PuLP).

Targets (muscle gain, 1 person, 4-meal Chinese home cooking):
  - Calories:  2000 kcal/day  (±300, i.e. 1700–2300)
  - Protein:   ≥90 g/day per day (weekly avg ~120 g)
  - Fat:       ≥35 g, ≤100 g/day
  - Carbs:     ≥180 g/day
  - Cook time: ≤25 min per meal slot

Variety constraints:
  - Same recipe ≤ 3 times per week
  - Egg-based recipes ≤ 2 per day
  - Steak ≤ 3 times per week
"""

from dataclasses import dataclass
from pulp import (
    LpProblem, LpMinimize, LpVariable, lpSum,
    LpBinary, LpStatus, value, PULP_CBC_CMD,
)
from .data_loader import Recipe


DAYS = list(range(7))
MEALS = ["breakfast", "snack", "lunch", "dinner"]

# Nutritional targets per day (realistic 4-meal Chinese home cooking)
TARGET_CALORIES = 2000
CALORIES_SLACK = 300
MIN_PROTEIN = 90
MAX_FAT = 100
MIN_FAT = 35
MIN_CARBS = 180
MAX_COOK_MIN = 25

# Variety limits
MAX_RECIPE_USES_PER_WEEK = 3
MAX_EGG_MEALS_PER_DAY = 2
MAX_STEAK_PER_WEEK = 3

EGG_RECIPES = {
    "boiled_egg_milk", "steamed_egg", "marinated_egg_oatmeal",
    "congee_pork_egg", "millet_egg", "soy_milk_tea_egg",
    "tomato_egg_rice", "egg_fried_rice", "egg_fried_rice_veggie",
    "tomato_egg_noodle", "leftover_poached_egg",
    "tomato_egg_soup_spinach_rice", "tomato_egg_stir_greens_rice",
    "shrimp_egg_rice", "tofu_egg_soup_greens_rice",
}
STEAK_RECIPES = {
    "steak_broccoli_rice", "steak_cabbage_rice", "steak_lettuce_rice",
}


@dataclass
class MealPlan:
    plan: dict[tuple[int, str], Recipe]  # (day, meal) -> Recipe
    daily_nutrition: list[dict]
    total_cost: float


def optimize(recipes: list[Recipe]):
    # Index recipes by meal type
    meal_recipes: dict[str, list[Recipe]] = {m: [] for m in MEALS}
    for r in recipes:
        for mt in r.meal_types:
            if mt in MEALS:
                meal_recipes[mt].append(r)

    prob = LpProblem("MealPlan", LpMinimize)

    # x[d][m][r] = 1 if recipe r is chosen for day d, meal m
    x: dict[tuple[int, str, str], LpVariable] = {}
    for d in DAYS:
        for m in MEALS:
            for r in meal_recipes[m]:
                x[d, m, r.id] = LpVariable(f"x_{d}_{m}_{r.id}", cat=LpBinary)

    # Objective: minimize total cost
    prob += lpSum(
        x[d, m, r.id] * r.cost_usd
        for d in DAYS
        for m in MEALS
        for r in meal_recipes[m]
    )

    # Constraint 1: exactly one recipe per meal slot
    for d in DAYS:
        for m in MEALS:
            prob += lpSum(x[d, m, r.id] for r in meal_recipes[m]) == 1

    # Constraint 2: cooking time ≤ MAX_COOK_MIN per slot
    for d in DAYS:
        for m in MEALS:
            for r in meal_recipes[m]:
                prob += x[d, m, r.id] * r.cook_time_min <= MAX_COOK_MIN

    # Constraint 3: daily calories within range
    for d in DAYS:
        daily_cal = lpSum(
            x[d, m, r.id] * r.calories
            for m in MEALS
            for r in meal_recipes[m]
        )
        prob += daily_cal >= TARGET_CALORIES - CALORIES_SLACK
        prob += daily_cal <= TARGET_CALORIES + CALORIES_SLACK

    # Constraint 4: daily protein ≥ MIN_PROTEIN
    for d in DAYS:
        prob += lpSum(
            x[d, m, r.id] * r.protein
            for m in MEALS
            for r in meal_recipes[m]
        ) >= MIN_PROTEIN

    # Constraint 5: daily fat bounds
    for d in DAYS:
        daily_fat = lpSum(
            x[d, m, r.id] * r.fat
            for m in MEALS
            for r in meal_recipes[m]
        )
        prob += daily_fat >= MIN_FAT
        prob += daily_fat <= MAX_FAT

    # Constraint 6: daily carbs ≥ MIN_CARBS
    for d in DAYS:
        prob += lpSum(
            x[d, m, r.id] * r.carbs
            for m in MEALS
            for r in meal_recipes[m]
        ) >= MIN_CARBS

    # Constraint 7: variety — same recipe ≤ MAX_RECIPE_USES_PER_WEEK times/week
    all_recipe_ids = {r.id for r in recipes}
    for rid in all_recipe_ids:
        weekly_use = lpSum(
            x[d, m, rid]
            for d in DAYS
            for m in MEALS
            if (d, m, rid) in x
        )
        prob += weekly_use <= MAX_RECIPE_USES_PER_WEEK

    # Constraint 8: egg dishes ≤ MAX_EGG_MEALS_PER_DAY per day
    for d in DAYS:
        prob += lpSum(
            x[d, m, rid]
            for m in MEALS
            for rid in EGG_RECIPES
            if (d, m, rid) in x
        ) <= MAX_EGG_MEALS_PER_DAY

    # Constraint 9: steak ≤ MAX_STEAK_PER_WEEK times per week
    prob += lpSum(
        x[d, m, rid]
        for d in DAYS
        for m in MEALS
        for rid in STEAK_RECIPES
        if (d, m, rid) in x
    ) <= MAX_STEAK_PER_WEEK

    # Solve (suppress output; 60s time limit, 1% optimality gap)
    prob.solve(PULP_CBC_CMD(msg=0, timeLimit=60, gapRel=0.01))

    if value(prob.objective) is None:
        return None

    # Extract solution
    recipe_map = {r.id: r for r in recipes}
    plan: dict[tuple[int, str], Recipe] = {}
    for d in DAYS:
        for m in MEALS:
            for r in meal_recipes[m]:
                if value(x[d, m, r.id]) > 0.5:
                    plan[d, m] = r

    # Daily nutrition summary
    daily_nutrition = []
    for d in DAYS:
        totals = {"calories": 0.0, "protein": 0.0, "fat": 0.0, "carbs": 0.0, "cost": 0.0}
        for m in MEALS:
            r = plan.get((d, m))
            if r:
                totals["calories"] += r.calories
                totals["protein"] += r.protein
                totals["fat"] += r.fat
                totals["carbs"] += r.carbs
                totals["cost"] += r.cost_usd
        daily_nutrition.append(totals)

    total_cost = sum(d["cost"] for d in daily_nutrition)
    return MealPlan(plan=plan, daily_nutrition=daily_nutrition, total_cost=total_cost)
