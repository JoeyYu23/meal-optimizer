"""Format meal plan output and generate shopping list."""

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from .model import MealPlan, DAYS, MEALS

DAY_NAMES = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
MEAL_NAMES = {"breakfast": "早餐", "snack": "加餐", "lunch": "午餐", "dinner": "晚餐"}

console = Console()


def print_plan(meal_plan: MealPlan) -> None:
    console.print(Panel.fit(
        "[bold cyan]🍱 每周餐食优化计划[/bold cyan]\n"
        "[dim]目标：增肌 2000 kcal/天 | 蛋白质 ≥90g/天 | 成本最小化[/dim]",
        box=box.DOUBLE
    ))

    # Weekly meal table
    table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold magenta")
    table.add_column("", style="bold", width=4)
    for m in MEALS:
        table.add_column(MEAL_NAMES[m], min_width=18)

    for d in DAYS:
        row = [DAY_NAMES[d]]
        for m in MEALS:
            recipe = meal_plan.plan.get((d, m))
            row.append(recipe.name if recipe else "-")
        table.add_row(*row)

    console.print(table)

    # Daily nutrition table
    console.print("\n[bold]📊 每日营养 & 成本[/bold]")
    nt = Table(box=box.SIMPLE, show_header=True, header_style="bold green")
    nt.add_column("", style="bold", width=4)
    nt.add_column("热量(kcal)", justify="right")
    nt.add_column("蛋白质(g)", justify="right")
    nt.add_column("脂肪(g)", justify="right")
    nt.add_column("碳水(g)", justify="right")
    nt.add_column("成本($)", justify="right")

    for d, nut in enumerate(meal_plan.daily_nutrition):
        cal_color = "green" if 2350 <= nut["calories"] <= 2850 else "red"
        prot_color = "green" if nut["protein"] >= 90 else "red"
        nt.add_row(
            DAY_NAMES[d],
            f"[{cal_color}]{nut['calories']:.0f}[/{cal_color}]",
            f"[{prot_color}]{nut['protein']:.0f}[/{prot_color}]",
            f"{nut['fat']:.0f}",
            f"{nut['carbs']:.0f}",
            f"[yellow]{nut['cost']:.2f}[/yellow]",
        )

    avg = {k: sum(d[k] for d in meal_plan.daily_nutrition) / 7
           for k in ["calories", "protein", "fat", "carbs", "cost"]}
    nt.add_section()
    nt.add_row(
        "[bold]均值[/bold]",
        f"[bold]{avg['calories']:.0f}[/bold]",
        f"[bold]{avg['protein']:.0f}[/bold]",
        f"[bold]{avg['fat']:.0f}[/bold]",
        f"[bold]{avg['carbs']:.0f}[/bold]",
        f"[bold yellow]{avg['cost']:.2f}[/bold yellow]",
    )
    console.print(nt)
    console.print(f"\n[bold yellow]周总成本：${meal_plan.total_cost:.2f}[/bold yellow]  "
                  f"[dim]（月均 ~${meal_plan.total_cost * 4.33:.0f}）[/dim]")

    # Shopping list
    console.print("\n[bold]🛒 Weee 采购清单（本周）[/bold]")
    ingredient_counts: Counter = Counter()
    for recipe in meal_plan.plan.values():
        for ing in recipe.ingredients:
            ingredient_counts[ing] += 1

    shop_table = Table(box=box.SIMPLE, show_header=True, header_style="bold blue")
    shop_table.add_column("食材", min_width=20)
    shop_table.add_column("出现次数", justify="right")
    shop_table.add_column("建议购买量")

    INGREDIENT_GUIDE = {
        "egg": ("鸡蛋", "1盒 (12个)"),
        "milk": ("牛奶", "2盒 (500ml×2)"),
        "tomato": ("西红柿", "8个"),
        "broccoli": ("西兰花", "2颗"),
        "spinach": ("菠菜", "2把"),
        "cucumber": ("黄瓜", "3根"),
        "cabbage": ("娃娃菜", "1棵"),
        "lettuce": ("生菜", "1棵"),
        "bok_choy": ("小青菜", "2把"),
        "rice": ("大米", "5磅"),
        "millet": ("小米", "1袋"),
        "century_egg": ("皮蛋", "1盒 (6个)"),
        "soy_milk": ("豆浆", "1瓶 (1L)"),
        "oats": ("燕麦片", "1袋"),
        "noodle": ("面条", "1包"),
        "beef_steak": ("牛排", "3块 (200g/块)"),
        "shrimp": ("冻虾仁", "1袋 (500g)"),
        "tofu": ("嫩豆腐", "2盒"),
        "peanut_butter": ("花生酱", "1瓶"),
        "protein_powder": ("蛋白粉", "按需"),
        "butter": ("黄油", "1块"),
        "oil": ("食用油", "按需 (已有则跳过)"),
        "soy_sauce": ("酱油", "按需 (已有则跳过)"),
        "oyster_sauce": ("蚝油", "按需 (已有则跳过)"),
        "garlic": ("大蒜", "1头"),
        "ginger": ("生姜", "1块"),
        "scallion": ("葱", "1把"),
        "black_pepper": ("黑胡椒粉", "1瓶 (已有则跳过)"),
        "salt": ("盐", "按需 (已有则跳过)"),
        "sugar": ("糖", "按需 (已有则跳过)"),
        "sesame_oil": ("香油", "1瓶"),
        "chicken_thigh": ("鸡腿", "4个"),
        "pork_loin": ("猪里脊", "500g"),
        "chicken_breast": ("鸡胸肉", "500g"),
        "greek_yogurt": ("希腊酸奶", "2盒"),
        "banana": ("香蕉", "1串"),
        "nuts": ("混合坚果", "1袋"),
        "apple": ("苹果", "3个"),
        "leftover": ("（剩菜，无需购买）", "-"),
    }

    for ing, count in sorted(ingredient_counts.items(), key=lambda x: -x[1]):
        if ing == "leftover":
            continue
        cn_name, qty = INGREDIENT_GUIDE.get(ing, (ing, "适量"))
        shop_table.add_row(cn_name, str(count), qty)

    console.print(shop_table)


def export_json(meal_plan: MealPlan, path: str) -> None:
    """Export meal plan as JSON for vitality dashboard consumption."""
    today = date.today()
    # Find the most recent Sunday (start of week)
    week_start = today - timedelta(days=(today.weekday() + 1) % 7)

    data = {
        "generated": today.isoformat(),
        "source": "meal-optimizer",
        "week_start": week_start.isoformat(),
        "days": [],
    }

    for d in DAYS:
        meals = {}
        for m in MEALS:
            recipe = meal_plan.plan.get((d, m))
            if recipe:
                meals[m] = {
                    "name": recipe.name,
                    "calories": round(recipe.calories),
                    "protein": round(recipe.protein),
                }
        nut = meal_plan.daily_nutrition[d]
        data["days"].append({
            "day": d,
            "day_name": DAY_NAMES[d],
            "meals": meals,
            "totals": {
                "calories": round(nut["calories"]),
                "protein": round(nut["protein"]),
                "fat": round(nut["fat"]),
                "carbs": round(nut["carbs"]),
                "cost": round(nut["cost"], 2),
            },
        })

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
