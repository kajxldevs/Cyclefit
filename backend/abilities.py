from database import get_connection
from auth import GetUserId

MOVEMENTS = ["pushup", "squat", "plank", "cardio"]
LEVELS = ["Full", "Modified", "NotYet"]  # "she can do it fully" / "with modification" / "not yet"


def SaveAbilities(Username, AbilityMap):
    """AbilityMap: dict like {'pushup': 'NotYet', 'squat': 'Modified', ...}"""
    UserId = GetUserId(Username)
    if UserId is None:
        return "User not found."

    conn = get_connection()
    cursor = conn.cursor()
    for Movement, Level in AbilityMap.items():
        if Movement not in MOVEMENTS or Level not in LEVELS:
            continue
        cursor.execute("""
            INSERT INTO abilities (user_id, movement, level)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, movement) DO UPDATE SET level = excluded.level
        """, (UserId, Movement, Level))
    conn.commit()
    conn.close()
    return "Abilities saved!"


def LoadAbilities(Username):
    UserId = GetUserId(Username)
    if UserId is None:
        return {}

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT movement, level FROM abilities WHERE user_id = ?", (UserId,))
    Rows = cursor.fetchall()
    conn.close()
    return {Row["movement"]: Row["level"] for Row in Rows}
