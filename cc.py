import sqlite3
import hashlib
import os
import random
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer


# ======================================================
# ❌ Configuration with Hardcoded Secrets (Bad Practice)
# ======================================================
ADMIN_PASSWORD = "12345"  # Hardcoded weak password
DATABASE_FILE = "insecure_users.db"


# ======================================================
# ❌ Insecure Database Initialization
# ======================================================
def init_db():
    if not os.path.exists(DATABASE_FILE):
        conn = sqlite3.connect(DATABASE_FILE)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                password TEXT
            );
        """)
        # Password stored using MD5 (weak + unsalted)
        weak_hash = hashlib.md5("password".encode()).hexdigest()
        c.execute("INSERT INTO users (username, password) VALUES ('admin', ?)", (weak_hash,))
        conn.commit()
        conn.close()


# ======================================================
# ❌ Insecure Token Generator (predictable)
# ======================================================
def generate_session_token():
    return str(random.randint(1000, 9999))  # predictable, brute-forceable


# ======================================================
# ❌ Insecure SQL Query (SQL Injection Vulnerability)
# ======================================================
def get_user(username):
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()

    # Unsafe string formatting into SQL query
    query = f"SELECT * FROM users WHERE username = '{username}';"
    print("[DEBUG] Executing insecure query:", query)

    c.execute(query)
    result = c.fetchone()
    conn.close()
    return result


# ======================================================
# ❌ Command Injection Vulnerability
# ======================================================
def insecure_system_command(cmd):
    print("[DEBUG] Running system command:", cmd)
    return subprocess.getoutput(cmd)  # dangerous, executes raw shell commands


# ======================================================
# ❌ Web Handler with Multiple Vulnerabilities
# ======================================================
class InsecureHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path.startswith("/login?user="):
            username = self.path.split("=")[1]

            user = get_user(username)
            if user:
                token = generate_session_token()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(f"Logged in as {username}. Token: {token}".encode())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"User not found")

        elif self.path.startswith("/run?cmd="):
            # User-supplied OS command (extremely unsafe)
            cmd = self.path.split("=")[1]
            output = insecure_system_command(cmd)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(output.encode())

        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Insecure demo server is running.")

    def log_message(self, format, *args):
        return  # suppress server logs for cleaner output


# ======================================================
# ❌ Main server start (no HTTPS, no auth)
# ======================================================
de
