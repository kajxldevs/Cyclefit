from datetime import datetime

from database import get_connection
from auth import GetUserId
from abilities import MOVEMENTS, LEVELS, SaveAbilities, LoadAbilities

GOAL_LABELS = {
    "General": "Build general strength and energy",
    "Pushup": "Learn a full push-up",
    "Pullup": "Learn a pull-up",
    "Flexibility": "Improve flexibility (touch your toes)",
    "Habit": "Build a consistent habit",
}

TIME_OPTIONS = (15, 30, 45)
DAYS_OPTIONS = ("2-3", "4-5", "daily")

# "General" has no ladder - the normal phase/energy/level plan is the whole
# thing, with no goal-specific drill layered on top.
NO_TRACK_GOALS = {"General", None, ""}

# Only push-ups have a directly matching ability question, so only that goal
# picks its starting stage from the ability check. Pull-ups, flexibility and
# habit start at stage 1, and she can move up herself if she is already past it.
_ABILITY_STARTING_STAGE = {
    "NotYet": 1,
    "Modified": 3,
    "Full": 4,
}


def GetStages(Goal):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT stage_order, stage_name, description, sessions_to_unlock, drill_1, drill_2
           FROM goal_progressions WHERE goal = ? ORDER BY stage_order""",
        (Goal,),
    )
    Rows = cursor.fetchall()
    conn.close()
    return [dict(Row) for Row in Rows]


def _StartingStage(Goal, Abilities):
    if Goal == "Pushup":
        return _ABILITY_STARTING_STAGE.get(Abilities.get("pushup"), 1)
    return 1


def _EnsureProgressRow(UserId, Goal, Abilities):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT current_stage, sessions_logged, last_logged_date FROM user_goal_progress WHERE user_id = ? AND goal = ?",
        (UserId, Goal),
    )
    Row = cursor.fetchone()
    if Row is None:
        StartStage = _StartingStage(Goal, Abilities)
        cursor.execute(
            "INSERT INTO user_goal_progress (user_id, goal, current_stage, sessions_logged, last_logged_date) VALUES (?, ?, ?, 0, NULL)",
            (UserId, Goal, StartStage),
        )
        conn.commit()
        conn.close()
        return {"current_stage": StartStage, "sessions_logged": 0, "last_logged_date": None}
    conn.close()
    return dict(Row)


def SaveGoalSetup(Username, Goal, TimeBudget, DaysPerWeek, AbilityMap):
    """Saves the goal, the default time per session, days per week and the
    ability check, then makes sure she has a progress row for that goal.
    Switching goals keeps each goal's own progress, so switching back later
    picks up where she left off."""
    UserId = GetUserId(Username)
    if UserId is None:
        return {"ok": False, "message": "User not found."}
    if Goal not in GOAL_LABELS:
        return {"ok": False, "message": "Please choose one of the goals."}
    if TimeBudget not in TIME_OPTIONS:
        return {"ok": False, "message": "Please choose how much time you have per session."}
    if DaysPerWeek not in DAYS_OPTIONS:
        return {"ok": False, "message": "Please choose how many days a week you can train."}

    Clean = {}
    for Movement in MOVEMENTS:
        Level = (AbilityMap or {}).get(Movement)
        if Level not in LEVELS:
            return {"ok": False, "message": f"Please answer the {Movement} question."}
        Clean[Movement] = Level

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE profiles SET goal = ?, time_budget = ?, days_per_week = ? WHERE user_id = ?",
        (Goal, TimeBudget, DaysPerWeek, UserId),
    )
    Updated = cursor.rowcount
    conn.commit()
    conn.close()

    if Updated == 0:
        return {"ok": False, "message": "Please create your profile first."}

    SaveAbilities(Username, Clean)
    if Goal not in NO_TRACK_GOALS:
        _EnsureProgressRow(UserId, Goal, Clean)

    State = GetGoalState(Username)
    State["message"] = "Goal saved!"
    return State


def LoadGoalSetup(Username):
    UserId = GetUserId(Username)
    if UserId is None:
        return None
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT goal, time_budget, days_per_week FROM profiles WHERE user_id = ?", (UserId,))
    Row = cursor.fetchone()
    conn.close()
    if Row is None or not Row["goal"]:
        return None
    return {"goal": Row["goal"], "time_budget": Row["time_budget"], "days_per_week": Row["days_per_week"]}


def GetCurrentStage(Username, Goal, Abilities=None):
    """The full picture for the dashboard: which stage she is on, how many
    sessions she has logged toward the next one, whether she is ready to move
    up (the auto-suggest), and the daily drills for the stage."""
    if Goal in NO_TRACK_GOALS:
        return None

    UserId = GetUserId(Username)
    if UserId is None:
        return None

    Progress = _EnsureProgressRow(UserId, Goal, Abilities or {})
    Stages = GetStages(Goal)
    if not Stages:
        return None

    StageInfo = next((s for s in Stages if s["stage_order"] == Progress["current_stage"]), Stages[0])
    IsFinal = Progress["current_stage"] >= len(Stages)
    Unlock = StageInfo["sessions_to_unlock"]
    Today = datetime.today().strftime("%d/%m/%Y")

    return {
        "goal": Goal,
        "stage_order": StageInfo["stage_order"],
        "stage_name": StageInfo["stage_name"],
        "description": StageInfo["description"],
        "drills": [d for d in (StageInfo["drill_1"], StageInfo["drill_2"]) if d],
        "sessions_logged": Progress["sessions_logged"],
        "sessions_to_unlock": Unlock,
        "total_stages": len(Stages),
        "is_final": IsFinal,
        "ready_to_advance": (not IsFinal) and Unlock > 0 and Progress["sessions_logged"] >= Unlock,
        "logged_today": Progress["last_logged_date"] == Today,
    }


def GetGoalState(Username):
    """Everything the dashboard and the workout builder need about her goal."""
    Setup = LoadGoalSetup(Username)
    if Setup is None:
        return None
    Abilities = LoadAbilities(Username)
    return {
        "ok": True,
        "goal": Setup["goal"],
        "goal_label": GOAL_LABELS.get(Setup["goal"], Setup["goal"]),
        "time_budget": Setup["time_budget"],
        "days_per_week": Setup["days_per_week"],
        "abilities": Abilities,
        "track": GetCurrentStage(Username, Setup["goal"], Abilities),
    }


def LogSession(Username, Goal):
    """Called when she taps 'I finished today's session'. Counts once per
    day. It never moves her up on its own: once she has logged enough
    sessions the state says ready_to_advance, and she decides (auto-suggest,
    with the choice left to her)."""
    if Goal in NO_TRACK_GOALS:
        return None

    UserId = GetUserId(Username)
    if UserId is None:
        return None

    _EnsureProgressRow(UserId, Goal, {})
    Today = datetime.today().strftime("%d/%m/%Y")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT sessions_logged, last_logged_date FROM user_goal_progress WHERE user_id = ? AND goal = ?",
        (UserId, Goal),
    )
    Row = cursor.fetchone()
    if Row["last_logged_date"] != Today:
        cursor.execute(
            "UPDATE user_goal_progress SET sessions_logged = ?, last_logged_date = ? WHERE user_id = ? AND goal = ?",
            (Row["sessions_logged"] + 1, Today, UserId, Goal),
        )
        conn.commit()
    conn.close()
    return GetCurrentStage(Username, Goal)


def ManualAdvance(Username, Goal):
    """Move up one stage now. Used both when the app suggests it and when she
    decides she is already past the current stage."""
    return _MoveStage(Username, Goal, +1)


def ManualStepBack(Username, Goal):
    """Move down one stage if a stage turned out too hard."""
    return _MoveStage(Username, Goal, -1)


def _MoveStage(Username, Goal, Step):
    if Goal in NO_TRACK_GOALS:
        return None

    UserId = GetUserId(Username)
    if UserId is None:
        return None

    _EnsureProgressRow(UserId, Goal, {})
    TotalStages = len(GetStages(Goal))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT current_stage FROM user_goal_progress WHERE user_id = ? AND goal = ?",
        (UserId, Goal),
    )
    NewStage = cursor.fetchone()["current_stage"] + Step
    if 1 <= NewStage <= TotalStages:
        cursor.execute(
            "UPDATE user_goal_progress SET current_stage = ?, sessions_logged = 0 WHERE user_id = ? AND goal = ?",
            (NewStage, UserId, Goal),
        )
        conn.commit()
    conn.close()
    return GetCurrentStage(Username, Goal)
