
import sqlite3
import hashlib
import secrets
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "shelloutpal.db"


def connect_db():
    return sqlite3.connect(DB_PATH)


# Create authentication table
def setup_auth_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS authentication (
                auth_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)


# Hash password
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


# Register password
def register_password(user_id, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    with connect_db() as conn:
        conn.execute("""
            INSERT INTO authentication
            (user_id, password_hash, salt)
            VALUES (?, ?, ?)
        """, (user_id, password_hash, salt))


# Verify password
def verify_password(username, password):
    with connect_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT users.user_id,
                   authentication.password_hash,
                   authentication.salt
            FROM users
            JOIN authentication
            ON users.user_id = authentication.user_id
            WHERE users.username = ?
        """, (username,))

        result = cursor.fetchone()

    if result is None:
        return False

    user_id, stored_hash, salt = result
    entered_hash = hash_password(password, salt)

    return secrets.compare_digest(
        stored_hash,
        entered_hash
    )

# Login GUI
import tkinter as tk
from tkinter import messagebox

# Register GUI
def register_gui():
    register_window = tk.Toplevel()
    register_window.title("ShellOutPal - Register")
    register_window.geometry("350x300")

    tk.Label(
        register_window,
        text="Create Account",
        font=("Arial", 16)
    ).pack(pady=15)

    tk.Label(register_window, text="Username").pack()
    username_entry = tk.Entry(register_window)
    username_entry.pack()

    tk.Label(register_window, text="Full Name").pack()
    fullname_entry = tk.Entry(register_window)
    fullname_entry.pack()

    tk.Label(register_window, text="Password").pack()
    password_entry = tk.Entry(register_window, show="*")
    password_entry.pack()

    def register():
        username = username_entry.get().strip()
        fullname = fullname_entry.get().strip()
        password = password_entry.get()

        if not username or not fullname or not password:
            messagebox.showerror("Error", "Please fill in all fields")
            return

        try:

            with connect_db() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO users (username, full_name, created_at)
                    VALUES (?, ?, datetime('now'))
                    """,
                    (username, fullname)
                )

                user_id = cursor.lastrowid

            register_password(user_id, password)

            messagebox.showinfo(
                "Success",
                "Registration successful! Please login."
            )

            register_window.destroy()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Username already exists"
            )

    tk.Button(
        register_window,
        text="Register",
        command=register
    ).pack(pady=15)

def login_gui():
    root = tk.Tk()
    root.title("ShellOutPal - Login")
    root.geometry("350x250")

    tk.Label(root, text="ShellOutPal Login",
             font=("Arial", 16)).pack(pady=15)

    tk.Label(root, text="Username").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    tk.Label(root, text="Password").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()

    def login():
        username = username_entry.get()
        password = password_entry.get()

        if verify_password(username, password):
            messagebox.showinfo("Success", "Login successful!")
            root.destroy()

            import profile_demo
        else:
            messagebox.showerror("Error", "Invalid username or password")

    tk.Button(root, text="Login", command=login).pack(pady=15)

    tk.Button(
    root,
    text="Register",
    command=register_gui
).pack(pady=5)

    root.mainloop()


if __name__ == "__main__":
    login_gui()