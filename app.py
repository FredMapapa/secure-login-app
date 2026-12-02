
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from http.cookies import SimpleCookie
import sqlite3
import hashlib
import hmac
import secrets
import re

class MyServer(BaseHTTPRequestHandler):

    def do_GET(self):

        # PROFILE
        if self.path == "/profile":

            cookie = SimpleCookie(self.headers.get("Cookie"))
            session_id = cookie.get("session_id")

            if session_id and session_id.value in sessions:
                username = sessions[session_id.value]

                self.send_response(200)
                self.end_headers()
                self.wfile.write(
                    f"Welcome, {username}! You are logged in.".encode()
                )

            else:
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b"Please log in first.")

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Page not found.")

    def do_POST(self):

        # LOGOUT
        if self.path == "/logout":

            cookie = SimpleCookie(self.headers.get("Cookie"))
            session_id = cookie.get("session_id")

            if session_id:
                sessions.pop(session_id.value, None)

            self.send_response(200)
            self.send_header(
                "Access-Control-Allow-Origin",
                "http://127.0.0.1:8000"
            )
            self.send_header(
                "Access-Control-Allow-Credentials",
                "true"
            )
            self.send_header(
                "Set-Cookie",
                "session_id=; Max-Age=0; HttpOnly; SameSite=Strict; Path=/"
            )
            self.end_headers()
            self.wfile.write(b"You have been logged out!")
            return

        # LOGIN
        if self.path == "/login":

            length = int(self.headers["Content-Length"])
            body = self.rfile.read(length).decode()

            data = parse_qs(body)

            username = data.get("username", [""])[0]
            password = data.get("password", [""])[0]

            # INPUT VALIDATION

            # Username validation
            if not username.strip():
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Username is required.")
                return

            if len(username) > 30:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Username is too long.")
                return

            if not re.fullmatch(r"[a-zA-Z0-9_]+", username):
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Username contains invalid characters.")
                return


            # Password validation
            if not password:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Password is required.")
                return

            if len(password) > 128:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Password is too long.")
                return

            connection = sqlite3.connect("users.db")
            cursor = connection.cursor()

            cursor.execute(
                "SELECT salt, password_hash FROM users WHERE username = ?",
                (username,)
            )

            user = cursor.fetchone()

            password_valid = False

            if user:
                salt = user[0]
                stored_hash = user[1]

                submitted_hash = hashlib.scrypt(
                    password.encode(),
                    salt=salt,
                    n=16384,
                    r=8,
                    p=1
                )

                password_valid = hmac.compare_digest(
                    submitted_hash,
                    stored_hash
                )

            connection.close()

            self.send_response(200)
            self.send_header(
                "Access-Control-Allow-Origin",
                "http://127.0.0.1:8000"
            )
            self.send_header(
                "Access-Control-Allow-Credentials",
                "true"
            )

            if password_valid:

                session_id = secrets.token_hex(32)
                sessions[session_id] = username

                self.send_header(
                    "Set-Cookie",
                    f"session_id={session_id}; HttpOnly; SameSite=Strict; Path=/"
                )

                self.end_headers()
                self.wfile.write(b"Login successful!")

            else:
                self.end_headers()
                self.wfile.write(b"Invalid username or password!")

            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Page not found.")


sessions = {}

server = HTTPServer(("127.0.0.1", 5000), MyServer)

print("Backend running on port 5000")

server.serve_forever()
