import hashlib
from database import get_connection


def HashPassword(Password):
    return hashlib.sha256(Password.encode()).hexdigest()


def Signup(Username, Password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = ?", (Username,))
    if cursor.fetchone():
        conn.close()
        return "Username already exists!"

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (Username, HashPassword(Password))
    )
    conn.commit()
    conn.close()
    return "Signup successful!"


def Login(Username, Password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", (Username,))
    User = cursor.fetchone()
    conn.close()

    if User is None:
        return "Username not found!"

    if User["password"] == HashPassword(Password):
        return "Login successful!"
    else:
        return "Wrong password!"


def GetUserId(Username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", (Username,))
    Row = cursor.fetchone()
    conn.close()
    return Row["id"] if Row else None