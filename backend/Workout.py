from database import get_connection

# Generic warmup/stretch content - same every session, on purpose. These are
# suggestions, not requirements, which is why the API also returns a "note"
# telling the user they can swap in their own routine.
WARMUP = [
    "Arm circles: 20 seconds each direction",
    "Bodyweight squats (slow): 10 reps",
    "Jumping jacks: 30 seconds",
    "Cat-Cow stretch: 6 slow rounds",
]

STRETCH = [
    "Standing forward fold: 30 seconds",
    "Child's Pose: 45 seconds",
    "Quad stretch (each leg): 20 seconds",
    "Deep breathing / box breathing: 5 rounds",
]

WARMUP_NOTE = "Follow this warmup or do your own - whatever gets your body moving works. (This is also a great thing to blog about: what does your own warmup routine look like?)"
STRETCH_NOTE = "Follow this stretch routine or do your own cool-down - either is fine. (Another good blog topic: your go-to post-workout stretch.)"


def GetPlan(Phase, Equipment, BodyPart):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT exercise FROM workout_exercises
           WHERE phase = ? AND equipment = ? AND body_part = ?
           ORDER BY sort_order""",
        (Phase, Equipment, BodyPart),
    )
    Rows = cursor.fetchall()
    conn.close()
    return [Row["exercise"] for Row in Rows]


def _IntensityTier(Energy):
    """Base effort tier from energy alone - _ApplyFitnessLevel below then
    adjusts it for her fitness level."""
    if Energy <= 2:
        return {"tier": "Rest / very light", "max_exercises": 1,
                "instruction": "Energy is very low today. Consider treating this as a rest day - the warmup and stretch below are enough on their own. If you do want to move, the one exercise below at an easy pace is plenty."}
    if Energy <= 4:
        return {"tier": "Light", "max_exercises": 2,
                "instruction": "Light session today. Do the exercises below at a slow, controlled pace and stop a couple of reps before failure."}
    if Energy <= 6:
        return {"tier": "Moderate", "max_exercises": 3,
                "instruction": "Moderate session today. Work through the exercises below at your normal pace."}
    if Energy <= 8:
        return {"tier": "Full", "max_exercises": None,
                "instruction": "Good energy today - the full plan below is on."}
    return {"tier": "Push", "max_exercises": None,
            "instruction": "High energy today. Full plan below, and if it feels easy, add an extra set to your favorite exercise."}


def _ApplyFitnessLevel(Tier, FitnessLevel, ListLength):
    """Fitness level is the second lever on top of energy: at the same
    energy, a Beginner and an Advanced user get a visibly different number
    of exercises and different guidance."""
    Level = (FitnessLevel or "Beginner").strip().capitalize()
    MaxEx = Tier["max_exercises"]
    Instruction = Tier["instruction"]

    if Level == "Beginner":
        MaxEx = 2 if MaxEx is None else min(MaxEx, 2)
        Instruction += " Beginner plan: focus on getting the form right on each exercise rather than rushing through more of them."
    elif Level == "Advanced":
        if MaxEx is not None:
            MaxEx = min(MaxEx + 1, ListLength)
        Instruction += " Advanced plan: if this still feels light, add a finishing superset or an extra set on the last exercise."
    else:
        Instruction += " Intermediate plan: stick to the rep ranges as written."

    return MaxEx, Instruction


def _TimeLimits(Minutes):
    """How much fits in the time she has today. This is a third lever,
    separate from energy and level: a 15 minute day is short no matter how
    good she feels."""
    if not Minutes:
        return {"max_exercises": None, "max_drills": 2, "max_extras": None, "note": ""}
    if Minutes <= 15:
        return {"max_exercises": 2, "max_drills": 1, "max_extras": 2,
                "note": "You have about 15 minutes today, so this is a short session: a quick warmup, fewer exercises and a quick stretch."}
    if Minutes <= 30:
        return {"max_exercises": 3, "max_drills": 2, "max_extras": 3,
                "note": "You have about 30 minutes today, so the plan is trimmed to fit."}
    return {"max_exercises": None, "max_drills": 2, "max_extras": None,
            "note": "You have 45 minutes or more today, so nothing is trimmed for time."}


def _MinCap(*Caps):
    Real = [C for C in Caps if C is not None]
    return min(Real) if Real else None


def _AdaptToAbility(Items, Abilities):
    """Swaps out exercises she cannot do yet for an easier version, so a
    beginner is never handed a full push-up or a jump squat she cannot do.
    Ability levels are Full / Modified / NotYet per movement. The matching is
    by exercise name, so new exercises added to the library should be checked
    against these rules."""
    if not Abilities:
        return [(Item, None) for Item in Items]

    PushUp = Abilities.get("pushup")
    Squat = Abilities.get("squat")
    Plank = Abilities.get("plank")
    Cardio = Abilities.get("cardio")

    Adapted, Seen = [], set()
    for Item in Items:
        Low = Item.lower()
        New = None
        Note = None

        if "push-up" in Low and not Low.startswith(("wall push-up", "knee push-up", "incline push-up")):
            if PushUp == "NotYet":
                New = "Wall Push-ups: 3 x 12"
                Note = "Push-ups were swapped for wall push-ups to match your current level."
            elif PushUp == "Modified":
                New = "Knee Push-ups: 3 x 10"
                Note = "Push-ups were swapped for knee push-ups to match your current level."

        if New is None and "squat" in Low and not Low.startswith(("chair squat", "box squat")):
            if Squat == "NotYet":
                New = "Chair Squats (sit down and stand back up): 3 x 10"
                Note = "Squats were swapped for chair squats to match your current level."
            elif Squat == "Modified":
                New = "Box Squats (lower to a chair or bench, then stand): 3 x 10"
                Note = "Squats were swapped for box squats to match your current level."

        if New is None and "plank" in Low and not Low.startswith("knee plank"):
            if Plank in ("NotYet", "Modified"):
                New = "Knee Plank Hold: 3 x 20 seconds"
                Note = "Plank exercises were swapped for a knee plank hold to match your current level."

        if New is None and Cardio in ("NotYet", "Modified") and any(w in Low for w in ("jump", "sled")):
            New = "Marching in place (gentle pace): 45 seconds" if Cardio == "NotYet" else "Low-impact Step Jacks: 45 seconds"
            Note = "High-impact moves were swapped for a gentler version to match your current level."

        Final = New or Item
        if Final not in Seen:
            Seen.add(Final)
            Adapted.append((Final, Note if New else None))

    return Adapted


def GetSmartPlan(Phase, Equipment, BodyPart, Mood, Energy, FitnessLevel="Beginner",
                 TimeBudget=None, Abilities=None, Track=None):
    # Equipment and BodyPart are always the user's own manual pick. Everything
    # else adapts: phase (from her cycle, shifted by mood and energy), how much
    # of the list (energy, then fitness level, then the time she has today),
    # which exercises (swapped for her current abilities), and the goal drills
    # for her current stage (if she has a goal with a ladder).
    Phases = ["Menstrual", "Follicular", "Ovulatory", "Luteal"]
    MoodLower = (Mood or "").lower()
    ChosenPhase = Phase if Phase in Phases else "Follicular"

    if Energy <= 3:
        ChosenPhase = "Menstrual"
    elif 4 <= Energy <= 6 and MoodLower in ["low", "okay"]:
        Idx = Phases.index(ChosenPhase)
        ChosenPhase = Phases[Idx - 1] if Idx > 0 else "Menstrual"
    elif 7 <= Energy <= 10 and MoodLower in ["good", "great"]:
        ChosenPhase = Phase

    FullPairs = _AdaptToAbility(GetPlan(ChosenPhase, Equipment, BodyPart), Abilities)
    BaseTier = _IntensityTier(Energy)
    LevelMax, Instruction = _ApplyFitnessLevel(BaseTier, FitnessLevel, len(FullPairs))
    Time = _TimeLimits(TimeBudget)
    MaxEx = _MinCap(LevelMax, Time["max_exercises"])
    ShownPairs = FullPairs[:MaxEx] if MaxEx else FullPairs

    if Time["note"]:
        Instruction += " " + Time["note"]

    WarmPairs = _AdaptToAbility(WARMUP, Abilities)
    Stretch = list(STRETCH)
    if Time["max_extras"]:
        WarmPairs = WarmPairs[:Time["max_extras"]]
        Stretch = Stretch[:Time["max_extras"]]

    Exercises = [Item for Item, _ in ShownPairs]
    Warmup = [Item for Item, _ in WarmPairs]
    # Only mention swaps for exercises that are actually being shown today.
    Notes = list(dict.fromkeys(N for _, N in ShownPairs + WarmPairs if N))

    GoalInfo, GoalDrills = None, []
    if Track:
        MaxDrills = Time["max_drills"]
        if Energy <= 2:
            MaxDrills = 1   # very low energy: keep the goal work to one gentle drill
        GoalDrills = Track["drills"][:MaxDrills]
        GoalInfo = {
            "label": Track.get("goal_label"),
            "stage": Track["stage_order"],
            "total_stages": Track["total_stages"],
            "stage_name": Track["stage_name"],
        }

    return {
        "phase_used": ChosenPhase,
        "calendar_phase": Phase,
        "intensity": BaseTier["tier"],
        "fitness_level": (FitnessLevel or "Beginner").strip().capitalize(),
        "instructions": Instruction,
        "adjustments": Notes,
        "warmup": Warmup,
        "warmup_note": WARMUP_NOTE,
        "goal": GoalInfo,
        "goal_drills": GoalDrills,
        "exercises": Exercises,
        "stretch": Stretch,
        "stretch_note": STRETCH_NOTE,
        "time_budget": TimeBudget,
    }


if __name__ == "__main__":
    from database import init_db
    init_db()
    Abilities = {"pushup": "NotYet", "squat": "Modified", "plank": "NotYet", "cardio": "Modified"}
    print(GetSmartPlan("Follicular", "Home", "Upper", "Good", 8, "Beginner", 15, Abilities))
