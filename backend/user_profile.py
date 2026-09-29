from database import get_connection
from auth import GetUserId


class user:

    FieldMap = {
        "Name": "name",
        "Age": "age",
        "Weight": "weight",
        "Height": "height",
        "ActivityLevel": "activity_level",
        "RecentPeriod": "recent_period",
        "Diet": "diet",
        "BleedDays": "bleed_days",
        "Equipment": "equipment",
        "FitnessLevel": "fitness_level",
    }

    def __init__(self, Username, Name, Age, Weight, Height, ActivityLevel, RecentPeriod, Diet,
                 BleedDays=5, Equipment="Home", FitnessLevel="Beginner"):
        self.Username = Username
        self.Name = Name
        self.Age = Age
        self.Weight = Weight
        self.Height = Height
        self.ActivityLevel = ActivityLevel
        self.RecentPeriod = RecentPeriod
        self.Diet = Diet
        self.BleedDays = BleedDays
        self.Equipment = Equipment
        self.FitnessLevel = FitnessLevel

    def SaveUser(self):
        UserId = GetUserId(self.Username)
        if UserId is None:
            return "User not found. Signup first."

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO profiles
                (user_id, name, age, weight, height, activity_level, recent_period, diet,
                 bleed_days, equipment, fitness_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                name = excluded.name,
                age = excluded.age,
                weight = excluded.weight,
                height = excluded.height,
                activity_level = excluded.activity_level,
                recent_period = excluded.recent_period,
                diet = excluded.diet,
                bleed_days = excluded.bleed_days,
                equipment = excluded.equipment,
                fitness_level = excluded.fitness_level
        """, (UserId, self.Name, self.Age, self.Weight, self.Height,
              self.ActivityLevel, self.RecentPeriod, self.Diet,
              self.BleedDays, self.Equipment, self.FitnessLevel))
        conn.commit()
        conn.close()
        return "Profile saved!"

    def LoadUser(self):
        UserId = GetUserId(self.Username)
        if UserId is None:
            return None

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM profiles WHERE user_id = ?", (UserId,))
        Row = cursor.fetchone()
        conn.close()

        if Row is None:
            return None

        return {
            "Name": Row["name"],
            "Age": Row["age"],
            "Weight": Row["weight"],
            "Height": Row["height"],
            "ActivityLevel": Row["activity_level"],
            "RecentPeriod": Row["recent_period"],
            "Diet": Row["diet"],
            "BleedDays": Row["bleed_days"],
            "Equipment": Row["equipment"],
            "FitnessLevel": Row["fitness_level"],
        }

    def UpdateUser(self, field, NewValue):
        UserId = GetUserId(self.Username)
        if UserId is None:
            return "User not found."
        if field not in self.FieldMap:
            return f"Unknown field: {field}"

        Column = self.FieldMap[field]
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE profiles SET {Column} = ? WHERE user_id = ?", (NewValue, UserId))
        conn.commit()
        conn.close()
        return "Updated!"


if __name__ == "__main__":
    from database import init_db
    from auth import Signup

    init_db()
    Signup("Kajal", "test123")   # no-op if she already exists
    Kajal = user("Kajal", "Kajal", 19, 68.8, 157, "moderate-4x a week", "28/03/2026", "Pure veg",
                 BleedDays=5, Equipment="Home", FitnessLevel="Beginner")
    print(Kajal.SaveUser())
    print(Kajal.LoadUser())
