from datetime import date, timedelta

from meal_utils import (
    UNITS_IN_TO_CM,
    UNITS_KG_TO_LB,
    UNITS_LB_TO_KG,
    calculate_bmr,
    fallback_meal_description,
    knapsack,
)
from wellness import _current_streak, _week_dates


def test_calculate_bmr_male_and_female():
    male = calculate_bmr(70, 175, 30, "Male")
    female = calculate_bmr(70, 175, 30, "Female")

    assert male == 9.99 * 70 + 6.25 * 175 - 4.92 * 30 + 5
    assert female == male - 166


def test_unit_conversion_constants_are_reciprocal():
    assert abs(1 * UNITS_KG_TO_LB * UNITS_LB_TO_KG - 1) < 1e-12
    assert abs(12 * UNITS_IN_TO_CM - 30.48) < 1e-3


def test_knapsack_returns_optimal_total_without_target_overflow():
    foods = {"grains": {"rice": 100, "bread": 60}, "protein": {"eggs": 40}}

    selected, total = knapsack(100, foods)

    assert total == 100
    calorie_lookup = {"rice": 100, "bread": 60, "eggs": 40}
    assert sum(calorie_lookup[item] for item in selected) == 100
    assert knapsack(0, foods) == ([], 0)
    assert knapsack(-10, foods) == ([], 0)


def test_fallback_description_handles_ingredients_and_empty_basket():
    description = fallback_meal_description("Lunch", ["grilled_chicken", "rice"], "hydration 2 L")
    assert "Simple lunch" in description
    assert "grilled chicken, rice" in description
    assert "hydration 2 L" in description

    empty = fallback_meal_description("Dinner", [])
    assert "no ingredients fit" in empty


def test_week_dates_and_current_streak():
    today = date(2026, 12, 9)
    dates = _week_dates(today)
    assert dates == [
        date(2026, 12, 7),
        date(2026, 12, 8),
        date(2026, 12, 9),
    ]

    qualifying = {today - timedelta(days=offset) for offset in range(3)}
    assert _current_streak(qualifying, today) == 3
    assert _current_streak(set(), today) == 0
