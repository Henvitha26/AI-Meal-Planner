import pytest

from meal_utils import calculate_bmr, knapsack


@pytest.mark.parametrize(
    ("target", "foods"),
    [
        (100, {"protein": {"eggs": 78}, "fruit": {"berries": 50}}),
        (500, {"protein": {"chicken": 165}, "grain": {"rice": 216}}),
        (1, {"empty": {"item": 0}}),
    ],
)
def test_knapsack_never_exceeds_target(target, foods):
    selected, calories = knapsack(target, foods)
    calorie_lookup = {
        item: value
        for group in foods.values()
        for item, value in group.items()
    }
    assert calories <= target
    assert sum(calorie_lookup[item] for item in selected) == calories


def test_bmr_regression_values():
    assert calculate_bmr(70, 175, 30, "Male") == pytest.approx(1650.45)
    assert calculate_bmr(70, 175, 30, "Female") == pytest.approx(1484.45)


@pytest.mark.parametrize("target", [-1, 0])
def test_knapsack_empty_target_regression(target):
    assert knapsack(target, {"protein": {"eggs": 78}}) == ([], 0)
