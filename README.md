# Meal Optimizer / 膳食优化器

A 7-day meal plan optimizer that uses Integer Linear Programming (ILP) to find the lowest-cost meal plan satisfying your daily calorie and protein targets.

基于整数线性规划（ILP）的7天膳食计划优化器，在满足每日热量与蛋白质目标的前提下，自动寻找成本最低的饮食方案。

---

## Features / 功能

- Optimizes a full 7-day plan (breakfast, lunch, dinner, snack) with ILP
- Supports Chinese, Western, or mixed cuisine filtering
- Configurable daily calorie and protein targets
- Exports results to JSON

---

## Install / 安装

```bash
pip install -e .
```

Or install dependencies manually:

```bash
pip install -r requirements.txt
```

---

## Usage / 使用方法

**Basic run (default targets: 2000 kcal / 100g protein):**
```bash
python main.py
```

**Custom nutritional targets:**
```bash
python main.py --calories 2200 --protein 130
```

**Cuisine filtering:**
```bash
# Chinese meals only (includes universal recipes)
python main.py --cuisine chinese

# Western meals only (includes universal recipes)
python main.py --cuisine western

# All cuisines mixed together (default)
python main.py --cuisine all

# Explicitly request both cuisines side by side
python main.py --cuisine mixed
```

**Export to JSON:**
```bash
python main.py --output-json plan.json
```

---

## Cuisine Options / 菜系选项

| Option | Description |
|--------|-------------|
| `all` | No filter — use every recipe in the database (default) |
| `chinese` | Chinese recipes + universal recipes (e.g. protein shake, nuts) |
| `western` | Western recipes + universal recipes |
| `mixed` | Same as `all` — explicitly include both Chinese and Western |

"Universal" recipes (e.g. protein shake, Greek yogurt, trail mix) are included in both `chinese` and `western` modes because they are not cuisine-specific.

---

## Nutritional Targets / 营养目标

| Target | Default | Flag |
|--------|---------|------|
| Daily calories | 2000 kcal | `--calories` |
| Minimum protein | 100 g | `--protein` |

The optimizer minimizes total weekly cost while meeting these constraints every day.

---

## Recipe Database / 食谱库

The recipe database lives in `data/recipes.json`. Each recipe has:

- `id` — unique slug
- `name` — display name (Chinese or English)
- `meal_types` — list of `breakfast`, `lunch`, `dinner`, `snack`, `side`
- `cuisine` — `"chinese"`, `"western"`, or `"universal"`
- `cook_time_min` — prep + cook time in minutes
- `cost_usd` — estimated cost per serving in USD
- `nutrition` — `calories`, `protein`, `fat`, `carbs` per serving

---

## Project Structure / 项目结构

```
meal-optimizer/
├── data/
│   └── recipes.json        # recipe database
├── meal_optimizer/
│   ├── data_loader.py      # Recipe dataclass + loaders
│   ├── model.py            # ILP optimization (do not modify)
│   └── formatter.py        # output formatting (do not modify)
├── main.py                 # CLI entry point
├── requirements.txt
└── README.md
```
