UNITS_CM_TO_IN = 0.393701
UNITS_KG_TO_LB = 2.20462
UNITS_LB_TO_KG = 1 / UNITS_KG_TO_LB
UNITS_IN_TO_CM = 1 / UNITS_CM_TO_IN


def fallback_meal_description(meal_name, ingredients, health_context_summary=""):
    ingredient_names = [item.replace("_", " ") for item in ingredients]
    if not ingredient_names:
        return (
            f"AI descriptions are unavailable, and no ingredients fit the {meal_name.lower()} "
            "calorie target. Adjust the information or try a different target."
        )

    context_note = (
        f" Recent health tracking: {health_context_summary}."
        if health_context_summary
        else ""
    )
    return (
        f"**Simple {meal_name.lower()} idea (AI unavailable):** "
        f"Use the selected ingredients: {', '.join(ingredient_names)}. "
        "Combine ingredients that suit your preferences, and cook any raw ingredients "
        f"safely.{context_note} This is a basic suggestion, not an AI-generated recipe."
    )


def calculate_bmr(weight, height, age, gender):
    if gender == "Male":
        return 9.99 * weight + 6.25 * height - 4.92 * age + 5
    return 9.99 * weight + 6.25 * height - 4.92 * age - 161


def generate_items_list(target_calories, food_groups):
    import random

    calories = 0
    selected_items = []
    total_items = set()
    for foods in food_groups.values():
        total_items.update(foods.keys())

    while abs(calories - target_calories) >= 10 and len(selected_items) < len(total_items):
        group = random.choice(list(food_groups.keys()))
        foods = food_groups[group]
        item = random.choice(list(foods.keys()))

        if item not in selected_items:
            cals = foods[item]
            if calories + cals <= target_calories:
                selected_items.append(item)
                calories += cals

    return selected_items, calories


def knapsack(target_calories, food_groups):
    if target_calories <= 0:
        return [], 0

    items = [
        (calories, item)
        for foods in food_groups.values()
        for item, calories in foods.items()
    ]
    n = len(items)
    dp = [[0 for _ in range(target_calories + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        for j in range(target_calories + 1):
            value, _ = items[i - 1]
            if value > j:
                dp[i][j] = dp[i - 1][j]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - value] + value)

    selected_items = []
    j = target_calories
    for i in range(n, 0, -1):
        if dp[i][j] != dp[i - 1][j]:
            _, item = items[i - 1]
            selected_items.append(item)
            j -= items[i - 1][0]

    return selected_items, dp[n][target_calories]
