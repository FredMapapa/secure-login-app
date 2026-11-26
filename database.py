import sqlite3
import hashlib
import secrets

connection = sqlite3.connect("users.db")
cursor = connection.cursor()

cursor.execute("""
DROP TABLE IF EXISTS users
""")

cursor.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    salt BLOB,
    password_hash BLOB
)
""")

password = "test123"

salt = secrets.token_bytes(16)

password_hash = hashlib.scrypt(
    password.encode(),
    salt=salt,
    n=16384,
    r=8,
    p=1
)

cursor.execute(
    "INSERT INTO users (username, salt, password_hash) VALUES (?, ?, ?)",
    ("frederic", salt, password_hash)
)

connection.commit()
connection.close()

print("User added with hashed password!")
