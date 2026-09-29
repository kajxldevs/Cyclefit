from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import init_db
from auth import Signup, Login, GetUserId
from user_profile import user
from bmi import CalculateBMI
from Cycle import Phase as GetCyclePhase
from Workout import GetSmartPlan
from mood import SaveMood, LoadMoods
from goals import (SaveGoalSetup, GetGoalState, LogSession, ManualAdvance,
                   ManualStepBack, GOAL_LABELS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()   # creates cyclefit.db and its tables if they don't exist yet
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "CycleFit API is running"}


class SignupData(BaseModel):
    username: str
    password: str

@app.post("/signup")
def signup(data: SignupData):
    result = Signup(data.username, data.password)
    return {"message": result}


class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginData):
    result = Login(data.username, data.password)
    return {"message": result}


class ProfileData(BaseModel):
    username: str
    name: str
    age: int
    weight: float
    height: float
    activity_level: str
    recent_period: str
    diet: str
    bleed_days: int = 5
    equipment: str = "Home"
    fitness_level: str = "Beginner"

@app.post("/profile")
def save_profile(data: ProfileData):
    # Every write here is scoped to this one username's row via GetUserId,
    # so one account can never read or overwrite another account's profile.
    User = user(data.username, data.name, data.age, data.weight, data.height,
                data.activity_level, data.recent_period, data.diet,
                data.bleed_days, data.equipment, data.fitness_level)
    result = User.SaveUser()
    return {"message": result}

@app.get("/profile")
def get_profile(username: str):
    if GetUserId(username) is None:
        return {"message": "No profile found."}
    User = user(username, "", 0, 0, 0, "", "", "")
    Data = User.LoadUser()
    if Data is None:
        return {"message": "No profile found."}
    return Data


@app.get("/cycle")
def cycle_phase(username: str):
    """Phase is always derived from this user's own saved profile -
    the client can never pass someone else's period date in."""
    User = user(username, "", 0, 0, 0, "", "", "")
    Data = User.LoadUser()
    if Data is None or not Data.get("RecentPeriod"):
        return {"message": "No profile found. Please complete your profile first."}
    day, phase = GetCyclePhase(Data["RecentPeriod"], Data.get("BleedDays", 5))
    return {"day": day, "phase": phase}


@app.get("/bmi")
def bmi(weight: float, height: float):
    bmi_val, category = CalculateBMI(weight, height)
    return {"bmi": round(bmi_val, 1), "category": category}


@app.get("/workout")
def workout(username: str, equipment: str, body_part: str, mood: str = None,
            energy: int = None, minutes: int = None):
    """
    Equipment and body part are always the user's own manual pick for today.
    Everything else adapts automatically: the phase (from her cycle, shifted
    by mood and energy), how much of the list she gets (energy, fitness level
    and the time she has today), which exercises appear (swapped for what she
    can do right now), and the goal drills for her current stage.

    mood/energy/minutes are read from what is on the page right now if the
    client sends them. If not, we fall back to her latest saved check-in and
    her default time per session.
    """
    User = user(username, "", 0, 0, 0, "", "", "")
    Profile = User.LoadUser()
    if Profile is None or not Profile.get("RecentPeriod"):
        return {"message": "No profile found. Please complete your profile first."}

    _, calendar_phase = GetCyclePhase(Profile["RecentPeriod"], Profile.get("BleedDays", 5))

    if mood is None or energy is None:
        Moods = LoadMoods(username)
        if Moods:
            mood, energy = Moods[0]["mood"], Moods[0]["energy"]
        else:
            mood, energy = "Okay", 6  # neutral default until they check in today

    GoalState = GetGoalState(username)
    Abilities = GoalState["abilities"] if GoalState else {}
    Track = None
    if GoalState and GoalState["track"]:
        Track = dict(GoalState["track"])
        Track["goal_label"] = GoalState["goal_label"]
    TimeBudget = minutes or (GoalState["time_budget"] if GoalState else None)

    Result = GetSmartPlan(calendar_phase, equipment.capitalize(), body_part.capitalize(),
                          mood, energy, Profile.get("FitnessLevel", "Beginner"),
                          TimeBudget, Abilities, Track)
    Result["calendar_phase"] = calendar_phase
    return Result


# ---------------- Goals: setup flow, progress, and stage changes ----------------

class GoalSetupData(BaseModel):
    username: str
    goal: str
    time_budget: int
    days_per_week: str
    abilities: dict

@app.post("/goals/setup")
def goals_setup(data: GoalSetupData):
    return SaveGoalSetup(data.username, data.goal, data.time_budget,
                         data.days_per_week, data.abilities)

@app.get("/goals")
def goals_get(username: str):
    State = GetGoalState(username)
    if State is None:
        return {"ok": False, "message": "No goal set yet."}
    return State


class GoalActionData(BaseModel):
    username: str

def _GoalAction(username, action):
    State = GetGoalState(username)
    if State is None:
        return {"ok": False, "message": "No goal set yet."}
    Track = action(username, State["goal"])
    if Track is None:
        return {"ok": False, "message": "This goal has no stages to track."}
    return GetGoalState(username)

@app.post("/goals/log-session")
def goals_log_session(data: GoalActionData):
    return _GoalAction(data.username, LogSession)

@app.post("/goals/advance")
def goals_advance(data: GoalActionData):
    return _GoalAction(data.username, ManualAdvance)

@app.post("/goals/step-back")
def goals_step_back(data: GoalActionData):
    return _GoalAction(data.username, ManualStepBack)


class MoodData(BaseModel):
    username: str
    mood: str
    energy: int

@app.post("/mood")
def save_mood(data: MoodData):
    result = SaveMood(data.username, data.mood, data.energy)
    return {"message": result}

@app.get("/moods")
def get_moods(username: str):
    return {"moods": LoadMoods(username)}
