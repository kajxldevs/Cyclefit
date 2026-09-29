# One-time seed data for the `workout_exercises` table.
# This replaces Workout.json - it's the same exercise library, transcribed
# straight from it, with one bug fixed: the phase was keyed "Ovulation"
# here, but Cycle.py has always returned "Ovulatory", so ovulatory-phase
# workouts were silently coming back empty. Standardized on "Ovulatory".
#
# Note: the original JSON also had a "Yoga" list per phase, but no part of
# the app (frontend or API) ever exposed a Yoga equipment option - only
# Home/Gym - so those rows were unreachable dead data and weren't migrated.
# Say the word if you'd like a Yoga option wired in later.

WORKOUT_SEED = [
    # (phase, equipment, body_part, exercise, sort_order)

    # Menstrual
    ("Menstrual", "Gym", "Upper", "Lat Pulldowns: 3 x 15 (light, slow tempo)", 1),
    ("Menstrual", "Gym", "Upper", "Seated Cable Rows: 3 x 15 (light)", 2),
    ("Menstrual", "Gym", "Upper", "Dumbbell Lateral Raises: 3 x 15 (very light)", 3),
    ("Menstrual", "Gym", "Upper", "Band Pull-Aparts: 3 x 20", 4),
    ("Menstrual", "Gym", "Lower", "Leg Press: 3 x 15 (light)", 1),
    ("Menstrual", "Gym", "Lower", "Lying Leg Curls: 3 x 20 (light)", 2),
    ("Menstrual", "Gym", "Lower", "Glute Kickbacks (cable): 3 x 15 each", 3),
    ("Menstrual", "Gym", "Lower", "Pelvic Tilts & Bird-Dogs: 3 x 10 each", 4),
    ("Menstrual", "Home", "Upper", "Wall Push-ups: 3 x 20", 1),
    ("Menstrual", "Home", "Upper", "Floor I-Y-T Raises (lying on stomach): 3 x 10 each", 2),
    ("Menstrual", "Home", "Upper", "Resistance Band Rows (anchored to door): 3 x 20", 3),
    ("Menstrual", "Home", "Upper", "Cat-Cow stretches: 2 min", 4),
    ("Menstrual", "Home", "Lower", "Bodyweight Squats (slow, deep): 3 x 15", 1),
    ("Menstrual", "Home", "Lower", "Glute Bridges (feet on floor): 3 x 20", 2),
    ("Menstrual", "Home", "Lower", "Clamshells (with booty band): 3 x 20 each side", 3),
    ("Menstrual", "Home", "Lower", "Child's Pose to Downward Dog flow: 5 rounds", 4),

    # Follicular
    ("Follicular", "Gym", "Upper", "Barbell Bench Press: 4 x 8-10", 1),
    ("Follicular", "Gym", "Upper", "Dumbbell Shoulder Press: 4 x 10-12", 2),
    ("Follicular", "Gym", "Upper", "Bent-Over Barbell Rows: 4 x 10", 3),
    ("Follicular", "Gym", "Upper", "Cable Crossovers: 3 x 15", 4),
    ("Follicular", "Gym", "Lower", "Barbell Back Squats: 4 x 8-10", 1),
    ("Follicular", "Gym", "Lower", "Romanian Deadlifts (RDLs): 4 x 10-12", 2),
    ("Follicular", "Gym", "Lower", "Walking Dumbbell Lunges: 3 x 10 per leg", 3),
    ("Follicular", "Gym", "Lower", "Leg Press (heavy): 3 x 12", 4),
    ("Follicular", "Home", "Upper", "Decline Push-ups (feet elevated): 4 x 10-12", 1),
    ("Follicular", "Home", "Upper", "Pike Push-ups (for shoulders): 4 x 10", 2),
    ("Follicular", "Home", "Upper", "Single-Arm Rows (dumbbell/heavy backpack): 4 x 10 each", 3),
    ("Follicular", "Home", "Upper", "Tricep Dips (off chair): 3 x 15", 4),
    ("Follicular", "Home", "Lower", "Goblet Squats (hold dumbbell/heavy object): 4 x 10", 1),
    ("Follicular", "Home", "Lower", "Single-Leg RDLs (hold dumbbells): 4 x 10 each", 2),
    ("Follicular", "Home", "Lower", "Bulgarian Split Squats (rear foot on chair): 3 x 10 each", 3),
    ("Follicular", "Home", "Lower", "Jump Squats (explosive): 3 x 15", 4),

    # Ovulatory (was "Ovulation" in the old JSON - see note above)
    ("Ovulatory", "Gym", "Upper", "Heavy Barbell Overhead Press: 5 x 3-5", 1),
    ("Ovulatory", "Gym", "Upper", "Heavy Weighted Pull-ups (or Lat Pulldowns): 5 x 5", 2),
    ("Ovulatory", "Gym", "Upper", "Incline Dumbbell Press: 4 x 6-8", 3),
    ("Ovulatory", "Gym", "Upper", "Face Pulls: 3 x 15", 4),
    ("Ovulatory", "Gym", "Lower", "Barbell Hip Thrusts: 5 x 5 (HEAVY)", 1),
    ("Ovulatory", "Gym", "Lower", "Trap Bar Deadlifts: 5 x 3-5", 2),
    ("Ovulatory", "Gym", "Lower", "Hack Squats: 4 x 6-8", 3),
    ("Ovulatory", "Gym", "Lower", "Sled Pushes: 4 x 20 yards", 4),
    ("Ovulatory", "Home", "Upper", "Weighted Push-ups (plate/backpack on back): 5 x 5", 1),
    ("Ovulatory", "Home", "Upper", "Single-Arm Renegade Rows (in plank): 4 x 6 each", 2),
    ("Ovulatory", "Home", "Upper", "Handstand Push-ups (wall) or Pike Push-ups: 4 x 5", 3),
    ("Ovulatory", "Home", "Upper", "Heavy Band Overhead Press: 4 x 8", 4),
    ("Ovulatory", "Home", "Lower", "Pistol Squat Progressions (or weighted step-ups): 5 x 5 each", 1),
    ("Ovulatory", "Home", "Lower", "Dumbbell Sumo Squats (heavy): 5 x 6", 2),
    ("Ovulatory", "Home", "Lower", "Bicycle Crunches: 4 x 20", 3),
    ("Ovulatory", "Home", "Lower", "Broad Jumps (standing long jumps): 4 x 5", 4),

    # Luteal
    ("Luteal", "Gym", "Upper", "Dumbbell Chest Press (drop sets): 4 x 12, 10, 8", 1),
    ("Luteal", "Gym", "Upper", "Seated Cable Rows (drop sets): 4 x 15, 12, 10", 2),
    ("Luteal", "Gym", "Upper", "Dumbbell Upright Rows: 3 x 15", 3),
    ("Luteal", "Gym", "Upper", "Tricep Rope Pushdowns: 3 x 20", 4),
    ("Luteal", "Gym", "Lower", "Smith Machine Squats (high reps): 4 x 15", 1),
    ("Luteal", "Gym", "Lower", "Lying Leg Curls (drop set): 4 x 15, 12, 10", 2),
    ("Luteal", "Gym", "Lower", "Dumbbell Step-ups: 3 x 12 each", 3),
    ("Luteal", "Gym", "Lower", "Cable Pull-Throughs: 3 x 20", 4),
    ("Luteal", "Home", "Upper", "Diamond Push-ups: 4 x 15", 1),
    ("Luteal", "Home", "Upper", "Wide-Grip Push-ups: 4 x 15", 2),
    ("Luteal", "Home", "Upper", "Band Pull-Aparts + Band Press combo (superset): 3 x 20 each", 3),
    ("Luteal", "Home", "Upper", "Plank Shoulder Taps: 3 x 30 seconds", 4),
    ("Luteal", "Home", "Lower", "Sumo Goblet Squats (hold weight, go deep): 4 x 15", 1),
    ("Luteal", "Home", "Lower", "Donkey Kicks (with ankle weights/band): 4 x 20 each", 2),
    ("Luteal", "Home", "Lower", "Fire Hydrants: 4 x 20 each", 3),
    ("Luteal", "Home", "Lower", "Wall Sit (hold weight on lap): 3 x 45 seconds", 4),
]
