# One-time seed data for the `goal_progressions` table: the ladder of
# stages for each goal, in the same table-driven style as workout_seed.py.
#
# "General" (build general strength/energy) has no ladder on purpose - it
# just uses the normal phase/energy/level/equipment plan with no extra
# goal drill layered on top.
#
# drill_1 / drill_2 are the one or two daily exercises shown while she is
# on that stage. They are what she practices to unlock the next stage.

GOAL_SEED = [
    # (goal, stage_order, stage_name, description, sessions_to_unlock, drill_1, drill_2)

    # Push-up progression
    ("Pushup", 1, "Wall push-ups",
     "Stand an arm's length from a wall, hands flat against it, lower your chest toward the wall and push back. Builds the pushing pattern with minimal load.",
     3,
     "Wall Push-ups: 3 x 10 (body in one straight line)",
     "Wall Plank Hold: 3 x 20 seconds"),
    ("Pushup", 2, "Incline push-ups",
     "Hands on a sturdy chair, low table, or stairs; feet on the floor. Same movement as a push-up, with less of your bodyweight to press.",
     3,
     "Incline Push-ups (hands on a sturdy chair or counter): 3 x 8",
     "Slow Incline Lowering: 2 x 5 (lower for 3 seconds)"),
    ("Pushup", 3, "Knee push-ups",
     "Hands and knees on the floor, chest to the floor and back up, keeping a straight line from head to knees.",
     3,
     "Knee Push-ups: 3 x 8 (straight line from knees to head)",
     "Knee Plank Hold: 3 x 20 seconds"),
    ("Pushup", 4, "Full push-ups",
     "Hands and toes on the floor, straight line from head to heels, chest to the floor and back up.",
     0,
     "Full Push-ups: 3 x 5 (stop before your form breaks)",
     "Slow Lowering Push-ups: 2 x 5 (lower for 3 seconds, drop to your knees to come up)"),

    # Pull-up progression (needs a sturdy bar)
    ("Pullup", 1, "Dead hangs",
     "Hang from a bar with straight arms for as long as you can hold good form, for several rounds. Builds grip and shoulder strength.",
     3,
     "Dead Hang: 3 x 10 seconds",
     "Shoulder Blade Pulls (hang, then pull shoulder blades down): 3 x 6"),
    ("Pullup", 2, "Negative pull-ups",
     "Jump or step up to the top position (chin over the bar), then lower yourself down as slowly as you can control.",
     3,
     "Negative Pull-ups (lower for 4 to 5 seconds): 3 x 3",
     "Dead Hang: 2 x 20 seconds"),
    ("Pullup", 3, "Band-assisted pull-ups or inverted rows",
     "Use a resistance band looped over the bar for assistance, or do inverted rows under a low bar or sturdy table.",
     3,
     "Band-Assisted Pull-ups (or Inverted Rows under a bar you trust): 3 x 5",
     "Flexed-Arm Hang (chin over the bar): 3 x 10 seconds"),
    ("Pullup", 4, "Full pull-ups",
     "Dead hang to chin over the bar, under control, no assistance.",
     0,
     "Pull-ups: 3 x 3 (stop before your form breaks)",
     "Negative Pull-ups: 2 x 4"),

    # Flexibility progression (toe touch)
    ("Flexibility", 1, "Seated hamstring + calf stretch",
     "Sit with legs extended in front of you, reach toward your toes and hold. A basic daily stretch to build the habit.",
     3,
     "Seated Hamstring Stretch: 3 x 30 seconds each leg",
     "Wall Calf Stretch: 2 x 30 seconds each leg"),
    ("Flexibility", 2, "Standing forward fold (bent knees)",
     "Standing fold with soft, bent knees, letting your upper body hang toward the floor.",
     3,
     "Standing Forward Fold (knees soft): 3 x 30 seconds",
     "Cat-Cow: 6 slow rounds"),
    ("Flexibility", 3, "Standing forward fold (straight legs)",
     "Same fold with legs straight, reaching fingertips toward your shins.",
     3,
     "Straight-Leg Forward Fold (reach for your shins): 3 x 30 seconds",
     "Towel-Assisted Hamstring Stretch: 3 x 30 seconds each leg"),
    ("Flexibility", 4, "Full toe touch",
     "Straight-leg forward fold, fingertips or palms reaching the floor.",
     0,
     "Forward Fold to Toes (breathe out as you reach): 3 x 30 seconds",
     "Seated Reach for Toes: 3 x 30 seconds"),

    # Habit-building track - progress here is based on how many sessions
    # she has logged, not a specific movement.
    ("Habit", 1, "Getting started",
     "Log a few sessions to get the habit rolling.",
     3,
     "Anchor Session: pick just one exercise from today's workout and do it. Showing up counts.",
     None),
    ("Habit", 2, "Building the habit",
     "Keep showing up. Logging sessions regularly is what makes this stick.",
     4,
     "Anchor Session: do the warmup, one exercise you enjoy, then the stretch.",
     None),
    ("Habit", 3, "One week strong",
     "Most days logged now. It is starting to feel routine.",
     7,
     "Anchor Session: warmup, two exercises from today's workout, then the stretch.",
     None),
    ("Habit", 4, "Habit formed",
     "Consistency has become part of how you train.",
     0,
     "Full Session: follow today's whole plan at a pace that suits your energy.",
     None),
]
