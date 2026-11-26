
import sqlite3

connection = sqlite3.connect("users.db")
cursor = connection.cursor()

cursor.execute(
    "SELECT * FROM users WHERE username = ?",
    ("frederic",)
)

user = cursor.fetchone()

print(user)

connection.close()
