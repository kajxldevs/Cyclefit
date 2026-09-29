from datetime import datetime
from database import get_connection
from auth import GetUserId


def GetTodayMood():
    Mood = input("How are you feeling today? (Low/Okay/Good/Great): ")
    Energy = int(input("Rate your energy 1-10: "))
    return Mood, Energy


def SaveMood(Username, Mood, Energy):
    UserId = GetUserId(Username)
    if UserId is None:
        return "User not found."

    Today = datetime.today().strftime("%d/%m/%Y")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO moods (user_id, date, mood, energy) VALUES (?, ?, ?, ?)",
        (UserId, Today, Mood, Energy)
    )
    conn.commit()
    conn.close()
    return "Mood saved!"


def LoadMoods(Username):
    UserId = GetUserId(Username)
    if UserId is None:
        return []

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT date, mood, energy FROM moods WHERE user_id = ? ORDER BY id DESC",
        (UserId,)
    )
    Rows = cursor.fetchall()
    conn.close()

    return [{"date": Row["date"], "mood": Row["mood"], "energy": Row["energy"]} for Row in Rows]


if __name__ == "__main__":
    Mood, Energy = GetTodayMood()
    print(SaveMood("Kajal", Mood, Energy))
    print(LoadMoods("Kajal"))