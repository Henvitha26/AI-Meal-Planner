import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


PASSWORD_ITERATIONS = 310_000
DEFAULT_DB_PATH = Path(__file__).resolve().with_name("wellness.sqlite3")


def database_path():
    return Path(os.getenv("WELLNESS_DB_PATH", str(DEFAULT_DB_PATH))).expanduser()


@contextmanager
def _connection(path=None):
    db_path = Path(path) if path else database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(db_path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(path=None):
    with _connection(path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                username TEXT PRIMARY KEY,
                display_name TEXT NOT NULL DEFAULT '',
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                routine_activity TEXT NOT NULL DEFAULT 'Walk',
                routine_days TEXT NOT NULL DEFAULT '["Tuesday", "Thursday", "Saturday"]',
                routine_minutes INTEGER NOT NULL DEFAULT 30,
                sleep_goal_hours REAL NOT NULL DEFAULT 7,
                sleep_goal_nights INTEGER NOT NULL DEFAULT 5,
                workouts_goal INTEGER NOT NULL DEFAULT 3,
                active_minutes_goal INTEGER NOT NULL DEFAULT 150,
                hydration_goal_ml INTEGER NOT NULL DEFAULT 2000,
                hydration_days_goal INTEGER NOT NULL DEFAULT 5
            );
            CREATE TABLE IF NOT EXISTS sleep_logs (
                username TEXT NOT NULL REFERENCES profiles(username) ON DELETE CASCADE,
                log_date TEXT NOT NULL,
                hours REAL NOT NULL CHECK(hours >= 0 AND hours <= 24),
                quality TEXT NOT NULL,
                PRIMARY KEY (username, log_date)
            );
            CREATE TABLE IF NOT EXISTS workouts (
                workout_id TEXT PRIMARY KEY,
                username TEXT NOT NULL REFERENCES profiles(username) ON DELETE CASCADE,
                log_date TEXT NOT NULL,
                activity TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK(minutes > 0)
            );
            CREATE INDEX IF NOT EXISTS workouts_by_user_date
                ON workouts(username, log_date);
            CREATE TABLE IF NOT EXISTS hydration_logs (
                username TEXT NOT NULL REFERENCES profiles(username) ON DELETE CASCADE,
                log_date TEXT NOT NULL,
                amount_ml INTEGER NOT NULL CHECK(amount_ml >= 0),
                PRIMARY KEY (username, log_date)
            );
            """
        )
        columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(profiles)")
        }
        if "hydration_days_goal" not in columns:
            connection.execute(
                "ALTER TABLE profiles ADD COLUMN hydration_days_goal INTEGER NOT NULL DEFAULT 5"
            )
        if "display_name" not in columns:
            connection.execute(
                "ALTER TABLE profiles ADD COLUMN display_name TEXT NOT NULL DEFAULT ''"
            )
        connection.execute(
            "UPDATE profiles SET display_name = username WHERE display_name = ''"
        )


def register_profile(username, password, path=None, display_name=None):
    if not re.fullmatch(r"[a-z0-9_]{3,32}", username):
        raise ValueError("Use 3–32 lowercase letters, numbers, or underscores for your username.")
    if len(password) < 8:
        raise ValueError("Choose a password with at least 8 characters.")
    display_name = (display_name or username).strip()
    if not display_name or len(display_name) > 80:
        raise ValueError("Enter a display name between 1 and 80 characters.")

    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    with _connection(path) as connection:
        try:
            connection.execute(
                """
                INSERT INTO profiles (username, display_name, password_salt, password_hash)
                VALUES (?, ?, ?, ?)
                """,
                (username, display_name, salt, password_hash),
            )
        except sqlite3.IntegrityError:
            return False
    return True


def verify_profile(username, password, path=None):
    with _connection(path) as connection:
        row = connection.execute(
            "SELECT password_salt, password_hash FROM profiles WHERE username = ?",
            (username,),
        ).fetchone()
    if row is None:
        return False
    candidate = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), row["password_salt"], PASSWORD_ITERATIONS
    )
    return hmac.compare_digest(candidate, row["password_hash"])


def get_profile(username, path=None):
    with _connection(path) as connection:
        row = connection.execute(
            """
            SELECT username, display_name, routine_activity, routine_days, routine_minutes,
                   sleep_goal_hours, sleep_goal_nights, workouts_goal,
                   active_minutes_goal, hydration_goal_ml, hydration_days_goal
            FROM profiles WHERE username = ?
            """,
            (username,),
        ).fetchone()
    if row is None:
        return None
    return {
        "username": row["username"],
        "display_name": row["display_name"],
        "routine": {
            "activity": row["routine_activity"],
            "days": json.loads(row["routine_days"]),
            "minutes": row["routine_minutes"],
        },
        "goals": {
            "sleep_hours": row["sleep_goal_hours"],
            "sleep_nights": row["sleep_goal_nights"],
            "workouts": row["workouts_goal"],
            "active_minutes": row["active_minutes_goal"],
            "hydration_ml": row["hydration_goal_ml"],
            "hydration_days": row["hydration_days_goal"],
        },
    }


def save_profile_settings(username, routine, goals, path=None):
    with _connection(path) as connection:
        connection.execute(
            """
            UPDATE profiles
            SET routine_activity = ?, routine_days = ?, routine_minutes = ?,
                sleep_goal_hours = ?, sleep_goal_nights = ?, workouts_goal = ?,
                active_minutes_goal = ?, hydration_goal_ml = ?, hydration_days_goal = ?
            WHERE username = ?
            """,
            (
                routine["activity"],
                json.dumps(routine["days"]),
                routine["minutes"],
                goals["sleep_hours"],
                goals["sleep_nights"],
                goals["workouts"],
                goals["active_minutes"],
                goals["hydration_ml"],
                goals["hydration_days"],
                username,
            ),
        )


def get_sleep_logs(username, path=None):
    with _connection(path) as connection:
        rows = connection.execute(
            "SELECT log_date, hours, quality FROM sleep_logs WHERE username = ? ORDER BY log_date DESC",
            (username,),
        ).fetchall()
    return {
        row["log_date"]: {"hours": row["hours"], "quality": row["quality"]}
        for row in rows
    }


def save_sleep_log(username, log_date, hours, quality, path=None):
    with _connection(path) as connection:
        connection.execute(
            """
            INSERT INTO sleep_logs (username, log_date, hours, quality)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(username, log_date) DO UPDATE
            SET hours = excluded.hours, quality = excluded.quality
            """,
            (username, log_date, hours, quality),
        )


def delete_sleep_log(username, log_date, path=None):
    with _connection(path) as connection:
        connection.execute(
            "DELETE FROM sleep_logs WHERE username = ? AND log_date = ?",
            (username, log_date),
        )


def get_workouts(username, path=None):
    with _connection(path) as connection:
        rows = connection.execute(
            """
            SELECT workout_id, log_date, activity, minutes
            FROM workouts WHERE username = ? ORDER BY log_date DESC, rowid DESC
            """,
            (username,),
        ).fetchall()
    return [dict(row) for row in rows]


def save_workout(username, log_date, activity, minutes, workout_id=None, path=None):
    workout_id = workout_id or uuid4().hex
    with _connection(path) as connection:
        if connection.execute(
            "SELECT 1 FROM workouts WHERE workout_id = ? AND username = ?",
            (workout_id, username),
        ).fetchone():
            connection.execute(
                """
                UPDATE workouts SET log_date = ?, activity = ?, minutes = ?
                WHERE workout_id = ? AND username = ?
                """,
                (log_date, activity, minutes, workout_id, username),
            )
        else:
            connection.execute(
                """
                INSERT INTO workouts (workout_id, username, log_date, activity, minutes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (workout_id, username, log_date, activity, minutes),
            )
    return workout_id


def delete_workout(username, workout_id, path=None):
    with _connection(path) as connection:
        connection.execute(
            "DELETE FROM workouts WHERE username = ? AND workout_id = ?",
            (username, workout_id),
        )


def get_hydration_logs(username, path=None):
    with _connection(path) as connection:
        rows = connection.execute(
            "SELECT log_date, amount_ml FROM hydration_logs WHERE username = ? ORDER BY log_date DESC",
            (username,),
        ).fetchall()
    return {row["log_date"]: row["amount_ml"] for row in rows}


def save_hydration_log(username, log_date, amount_ml, path=None):
    with _connection(path) as connection:
        connection.execute(
            """
            INSERT INTO hydration_logs (username, log_date, amount_ml)
            VALUES (?, ?, ?)
            ON CONFLICT(username, log_date) DO UPDATE
            SET amount_ml = excluded.amount_ml
            """,
            (username, log_date, amount_ml),
        )


def delete_hydration_log(username, log_date, path=None):
    with _connection(path) as connection:
        connection.execute(
            "DELETE FROM hydration_logs WHERE username = ? AND log_date = ?",
            (username, log_date),
        )
