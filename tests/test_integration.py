from datetime import date, timedelta

import wellness_store as store
from meal_utils import calculate_bmr, knapsack
from wellness import _current_streak, _week_dates


def test_profile_wellness_to_meal_planning_workflow(db_path):
    store.initialize_database(db_path)
    assert store.register_profile(
        "alex",
        "password123",
        path=db_path,
        display_name="Alex",
    )

    goals = {
        "sleep_hours": 7,
        "sleep_nights": 5,
        "workouts": 3,
        "active_minutes": 150,
        "hydration_ml": 2000,
        "hydration_days": 5,
    }
    routine = {"activity": "Walk", "days": ["Monday", "Wednesday"], "minutes": 30}
    store.save_profile_settings("alex", routine, goals, db_path)

    today = date(2026, 12, 9)
    store.save_sleep_log("alex", today.isoformat(), 7.5, "Good", db_path)
    store.save_hydration_log("alex", today.isoformat(), 2250, db_path)
    store.save_workout("alex", today.isoformat(), "Walk", 35, path=db_path)

    profile = store.get_profile("alex", db_path)
    sleep = store.get_sleep_logs("alex", db_path)
    hydration = store.get_hydration_logs("alex", db_path)
    workouts = store.get_workouts("alex", db_path)

    assert profile["goals"] == goals
    assert profile["routine"] == routine
    assert sleep[today.isoformat()]["hours"] == 7.5
    assert hydration[today.isoformat()] == 2250
    assert workouts[0]["minutes"] == 35

    bmr = calculate_bmr(70, 175, 30, "Male")
    breakfast_target = int(round(bmr * 0.5))
    selected, calories = knapsack(
        breakfast_target,
        {
            "protein": {"eggs": 78},
            "whole_grains": {"oatmeal": 150},
            "fruits": {"berries": 50},
        },
    )
    assert selected
    assert calories <= breakfast_target

    week = _week_dates(today)
    assert week[-1] == today
    qualifying = {today - timedelta(days=offset) for offset in range(3)}
    assert _current_streak(qualifying, today) == 3
