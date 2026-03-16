#!/usr/bin/env python3
"""
Meal Plan Optimizer
-------------------
Generates an optimized 7-day meal plan using Integer Linear Programming.

Usage:
    python main.py
    python main.py --calories 2200 --protein 120        # custom targets
    python main.py --cuisine chinese                    # Chinese meals only
    python main.py --cuisine western                    # Western meals only
    python main.py --cuisine mixed                      # all cuisines
"""

import argparse
from pathlib import Path
from meal_optimizer.data_loader import load_recipes, filter_by_cuisine
from meal_optimizer.model import optimize, MIN_PROTEIN, TARGET_CALORIES
from meal_optimizer.formatter import print_plan, console

_CUISINE_FILTER: dict[str, list[str] | None] = {
    "chinese": ["chinese", "universal"],
    "western": ["western", "universal"],
    "mixed": None,
    "all": None,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Meal plan optimizer")
    parser.add_argument("--calories", type=int, default=TARGET_CALORIES,
                        help=f"Daily calorie target (default: {TARGET_CALORIES})")
    parser.add_argument("--protein", type=int, default=MIN_PROTEIN,
                        help=f"Min daily protein in grams (default: {MIN_PROTEIN})")
    parser.add_argument("--cuisine", type=str, default="all",
                        choices=["all", "chinese", "western", "mixed"],
                        help="Cuisine type: chinese, western, mixed (both), or all")
    parser.add_argument("--output-json", type=str, default=None,
                        help="Export meal plan to JSON file")
    args = parser.parse_args()

    # Patch targets if overridden
    if args.calories != TARGET_CALORIES or args.protein != MIN_PROTEIN:
        import meal_optimizer.model as m
        m.TARGET_CALORIES = args.calories
        m.MIN_PROTEIN = args.protein

    console.print("[dim]Loading recipes...[/dim]")
    recipes = load_recipes()

    allowed = _CUISINE_FILTER[args.cuisine]
    if allowed is not None:
        recipes = filter_by_cuisine(recipes, allowed)
        console.print(f"[dim]Cuisine filter: {args.cuisine} ({len(recipes)} recipes kept)[/dim]")

    console.print(f"[dim]Loaded {len(recipes)} recipes. Solving...[/dim]")

    result = optimize(recipes)

    if result is None:
        console.print("[bold red]No feasible solution found.[/bold red]")
        console.print("[dim]Try relaxing constraints (--calories, --protein)[/dim]")
        return

    print_plan(result)

    if args.output_json:
        from meal_optimizer.formatter import export_json
        export_json(result, args.output_json)
        console.print(f"[green]Exported to {args.output_json}[/green]")


if __name__ == "__main__":
    main()
