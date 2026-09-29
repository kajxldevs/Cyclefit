import sqlite3

from workout_seed import WORKOUT_SEED
from goal_seed import GOAL_SEED

DB_NAME = "cyclefit.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row       # lets us access columns by name, like Row["username"]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _ColumnNames(cursor, Table):
    cursor.execute(f"PRAGMA table_info({Table})")
    return [Row["name"] for Row in cursor.fetchall()]


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            weight REAL,
            height REAL,
            activity_level TEXT,
            recent_period TEXT,
            diet TEXT,
            bleed_days INTEGER,
            equipment TEXT,
            fitness_level TEXT,
            goal TEXT,
            time_budget INTEGER,
            days_per_week TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # CREATE TABLE IF NOT EXISTS never adds columns to a table that already
    # exists, so anyone whose cyclefit.db predates the goal setup flow needs
    # the new profile columns added in place (their data stays untouched).
    ProfileColumns = _ColumnNames(cursor, "profiles")
    for Column, ColumnType in (("goal", "TEXT"), ("time_budget", "INTEGER"), ("days_per_week", "TEXT")):
        if Column not in ProfileColumns:
            cursor.execute(f"ALTER TABLE profiles ADD COLUMN {Column} {ColumnType}")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS moods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            mood TEXT NOT NULL,
            energy INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Exercise library - reference data (doesn't vary per user), stored as a
    # table like everything else so there is no separate file format to keep
    # in sync with the database.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workout_exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase TEXT NOT NULL,
            equipment TEXT NOT NULL,
            body_part TEXT NOT NULL,
            exercise TEXT NOT NULL,
            sort_order INTEGER NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM workout_exercises")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            """INSERT INTO workout_exercises (phase, equipment, body_part, exercise, sort_order)
               VALUES (?, ?, ?, ?, ?)""",
            WORKOUT_SEED,
        )

    # One row per movement she has told us about ("can you do a push-up yet?").
    # Used to pick which stage of a goal she starts at, and to swap out
    # exercises in her regular plan that she cannot do yet.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS abilities (
            user_id INTEGER NOT NULL,
            movement TEXT NOT NULL,
            level TEXT NOT NULL,
            PRIMARY KEY (user_id, movement),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Reference data: the ladder of stages for each goal, seeded once from
    # goal_seed.py. It is only reference data, so if an older shape of the
    # table is found (no drill columns) it is safe to rebuild it.
    if "goal_progressions" in [Row["name"] for Row in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]:
        if "drill_1" not in _ColumnNames(cursor, "goal_progressions"):
            cursor.execute("DROP TABLE goal_progressions")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS goal_progressions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal TEXT NOT NULL,
            stage_order INTEGER NOT NULL,
            stage_name TEXT NOT NULL,
            description TEXT NOT NULL,
            sessions_to_unlock INTEGER NOT NULL,
            drill_1 TEXT,
            drill_2 TEXT
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM goal_progressions")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            """INSERT INTO goal_progressions
                   (goal, stage_order, stage_name, description, sessions_to_unlock, drill_1, drill_2)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            GOAL_SEED,
        )

    # Where she currently is on her goal's ladder, plus a same-day guard
    # (last_logged_date) so logging twice in one day does not count twice.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_goal_progress (
            user_id INTEGER NOT NULL,
            goal TEXT NOT NULL,
            current_stage INTEGER NOT NULL,
            sessions_logged INTEGER NOT NULL DEFAULT 0,
            last_logged_date TEXT,
            PRIMARY KEY (user_id, goal),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database ready: cyclefit.db")
