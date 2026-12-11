import pytest

import wellness_store as store


def test_profile_registration_validation_and_authentication(db_path):
    store.initialize_database(db_path)

    with pytest.raises(ValueError):
        store.register_profile("BAD USER", "validpass", path=db_path)
    with pytest.raises(ValueError):
        store.register_profile("valid_user", "short", path=db_path)
    with pytest.raises(ValueError):
        store.register_profile("valid_user", "validpass", path=db_path, display_name=" ")

    assert store.register_profile("valid_user", "validpass", path=db_path, display_name="Alex")
    assert not store.register_profile("valid_user", "anotherpass", path=db_path)
    assert store.verify_profile("valid_user", "validpass", path=db_path)
    assert not store.verify_profile("valid_user", "wrongpass", path=db_path)
    assert not store.verify_profile("missing", "validpass", path=db_path)


def test_profile_settings_and_log_crud(db_path):
    store.initialize_database(db_path)
    assert store.register_profile("alex", "password123", path=db_path, display_name="Alex")

    routine = {"activity": "Cycling", "days": ["Monday", "Friday"], "minutes": 45}
    goals = {
        "sleep_hours": 8,
        "sleep_nights": 6,
        "workouts": 4,
        "active_minutes": 180,
        "hydration_ml": 2500,
        "hydration_days": 5,
    }
    store.save_profile_settings("alex", routine, goals, db_path)

    profile = store.get_profile("alex", db_path)
    assert profile["display_name"] == "Alex"
    assert profile["routine"] == routine
    assert profile["goals"] == goals

    store.save_sleep_log("alex", "2026-12-07", 7.5, "Good", db_path)
    store.save_sleep_log("alex", "2026-12-07", 8.0, "Excellent", db_path)
    assert store.get_sleep_logs("alex", db_path)["2026-12-07"] == {
        "hours": 8.0,
        "quality": "Excellent",
    }
    store.delete_sleep_log("alex", "2026-12-07", db_path)
    assert store.get_sleep_logs("alex", db_path) == {}


def test_workout_hydration_crud_and_user_isolation(db_path):
    store.initialize_database(db_path)
    store.register_profile("alex", "password123", path=db_path)
    store.register_profile("sam", "password123", path=db_path)

    workout_id = store.save_workout("alex", "2026-12-08", "Walk", 30, path=db_path)
    store.save_workout("alex", "2026-12-08", "Run", 40, workout_id, db_path)
    assert store.get_workouts("alex", db_path) == [
        {
            "workout_id": workout_id,
            "log_date": "2026-12-08",
            "activity": "Run",
            "minutes": 40,
        }
    ]
    assert store.get_workouts("sam", db_path) == []

    store.delete_workout("alex", workout_id, db_path)
    assert store.get_workouts("alex", db_path) == []

    store.save_hydration_log("alex", "2026-12-08", 250, db_path)
    store.save_hydration_log("alex", "2026-12-08", 1750, db_path)
    assert store.get_hydration_logs("alex", db_path) == {"2026-12-08": 1750}
    store.delete_hydration_log("alex", "2026-12-08", db_path)
    assert store.get_hydration_logs("alex", db_path) == {}
