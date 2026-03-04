#!/usr/bin/env python3
"""
Meal Plan Optimizer
-------------------
Generates an optimized 7-day meal plan using Integer Linear Programming.

Usage:
    python main.py
    python main.py --calories 2200 --protein 120   # custom targets
"""

import argparse
from meal_optimizer.data_loader import load_recipes
from meal_optimizer.model import optimize, MIN_PROTEIN, TARGET_CALORIES
from meal_optimizer.formatter import print_plan, console


def main() -> None:
    parser = argparse.ArgumentParser(description="Meal plan optimizer")
    parser.add_argument("--calories", type=int, default=TARGET_CALORIES,
                        help=f"Daily calorie target (default: {TARGET_CALORIES})")
    parser.add_argument("--protein", type=int, default=MIN_PROTEIN,
                        help=f"Min daily protein in grams (default: {MIN_PROTEIN})")
    args = parser.parse_args()

    # Patch targets if overridden
    if args.calories != TARGET_CALORIES or args.protein != MIN_PROTEIN:
        import meal_optimizer.model as m
        m.TARGET_CALORIES = args.calories
        m.MIN_PROTEIN = args.protein

    console.print("[dim]Loading recipes...[/dim]")
    recipes = load_recipes()
    console.print(f"[dim]Loaded {len(recipes)} recipes. Solving...[/dim]")

    result = optimize(recipes)

    if result is None:
        console.print("[bold red]No feasible solution found.[/bold red]")
        console.print("[dim]Try relaxing constraints (--calories, --protein)[/dim]")
        return

    print_plan(result)


if __name__ == "__main__":
    main()
