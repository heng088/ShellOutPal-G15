
import sqlite3
import hashlib
import secrets
from pathlib import Path
import smtplib
import random
from email.message import EmailMessage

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

# Change password
def change_password(username, old_password, new_password):
    if not verify_password(username, old_password):
        return False

    salt = secrets.token_hex(16)
    password_hash = hash_password(new_password, salt)

    with connect_db() as conn:
        cursor = conn.execute("""
            UPDATE authentication
            SET password_hash = ?, salt = ?
            WHERE user_id = (
                SELECT user_id
                FROM users
                WHERE username = ?
            )
        """, (password_hash, salt, username))

        if cursor.rowcount == 0:
            return False

    return True

# Send OTP to email
import os
import smtplib
import secrets
import time
from email.message import EmailMessage

SENDER_EMAIL = os.getenv("SHELLOUTPAL_EMAIL")
SENDER_PASSWORD = os.getenv("SHELLOUTPAL_APP_PASSWORD")


def send_otp(receiver_email):
    otp = str(secrets.randbelow(900000) + 100000)

    msg = EmailMessage()
    msg["Subject"] = "ShellOutPal Password Reset OTP"
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver_email
    msg.set_content(
        f"Your ShellOutPal password reset OTP is: {otp}\n"
        "This code expires in 5 minutes."
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        return otp

    except Exception as e:
        print("Email sending failed:", e)
        return None
    
# Login GUI
import tkinter as tk
from tkinter import messagebox

# Register GUI
def register_gui():
    register_window = tk.Toplevel()
    register_window.title("ShellOutPal - Register")
    register_window.geometry("350x420")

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

    tk.Label(register_window, text="Email (Gmail)").pack()
    email_entry = tk.Entry(register_window)
    email_entry.pack()

    tk.Label(register_window, text="Password").pack()
    password_entry = tk.Entry(register_window, show="*")
    password_entry.pack()

    tk.Label(register_window, text="Confirm Password").pack()
    confirm_password_entry = tk.Entry(register_window, show="*")
    confirm_password_entry.pack()

    def toggle_password():
        if password_entry.cget("show") == "*":
            password_entry.config(show="")
            confirm_password_entry.config(show="")
            show_password_button.config(text="Hide Password")
        else:
            password_entry.config(show="*")
            confirm_password_entry.config(show="*")
            show_password_button.config(text="Show Password")

    show_password_button = tk.Button(
        register_window,
        text="Show Password",
        command=toggle_password
    )
    show_password_button.pack()

    def register():
        username = username_entry.get().strip()
        fullname = fullname_entry.get().strip()
        email = email_entry.get().strip()
        password = password_entry.get()
        confirm_password = confirm_password_entry.get()

        if not username or not fullname or not email or not password or not confirm_password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "Please enter a valid email address")
            return
        
        if len(password) < 8:
            messagebox.showerror(
                "Error",
                "Password must be at least 8 characters long"
            )
            return

        if not any(char.isalpha() for char in password):
            messagebox.showerror(
                "Error",
                "Password must contain at least one letter"
            )
            return

        if not any(char.isdigit() for char in password):
            messagebox.showerror(
                "Error",
                "Password must contain at least one number"
            )
            return
        
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return

        try:
            with connect_db() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO users (username, full_name, email, created_at)
                    VALUES (?, ?, ?, datetime('now'))
                    """,
                    (username, fullname, email)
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
# Reset Password GUI
def reset_password_gui():
        reset_window = tk.Toplevel()
        reset_window.title("ShellOutPal - Reset Password")
        reset_window.geometry("350x350")

        tk.Label(
            reset_window,
            text="Reset Password",
            font=("Arial", 16)
        ).pack(pady=15)

        tk.Label(reset_window, text="Username").pack()
        username_entry = tk.Entry(reset_window)
        username_entry.pack()

        tk.Label(reset_window, text="OTP Code").pack()
        otp_entry = tk.Entry(reset_window)
        otp_entry.pack()

        tk.Label(reset_window, text="New Password").pack()
        password_entry = tk.Entry(reset_window, show="*")
        password_entry.pack()

        tk.Label(reset_window, text="Confirm Password").pack()
        confirm_entry = tk.Entry(reset_window, show="*")
        confirm_entry.pack()

        generated_otp = None
        otp_expiry = 0

        def request_otp():
            nonlocal generated_otp, otp_expiry

            username = username_entry.get().strip()

            if not username:
                messagebox.showerror("Error", "Please enter username")
                return

            with connect_db() as conn:
                cursor = conn.execute(
                    "SELECT email FROM users WHERE username = ?",
                    (username,)
                )
                result = cursor.fetchone()

            if result is None or not result[0]:
                messagebox.showerror(
                    "Error",
                    "User not found or email unavailable"
                )
                return

            generated_otp = send_otp(result[0])

            if generated_otp is None:
                messagebox.showerror(
                    "Error",
                    "Failed to send OTP. Please check email configuration."
                )
                return

            otp_expiry = time.time() + 300

            messagebox.showinfo(
                "Success",
                "OTP sent to your registered email."
            )

        def reset_password():
            nonlocal generated_otp

            username = username_entry.get().strip()
            entered_otp = otp_entry.get().strip()
            new_password = password_entry.get()
            confirm_password = confirm_entry.get()

            if not username or not entered_otp or not new_password or not confirm_password:
                messagebox.showerror("Error", "Please fill in all fields")
                return

            if generated_otp is None:
                messagebox.showerror("Error", "Please request an OTP first")
                return

            if time.time() > otp_expiry:
                messagebox.showerror("Error", "OTP has expired")
                return

            if entered_otp != generated_otp:
                messagebox.showerror("Error", "Invalid OTP")
                return

            if len(new_password) < 8 or not any(c.isalpha() for c in new_password) or not any(c.isdigit() for c in new_password):
                messagebox.showerror(
                    "Error",
                    "Password must be at least 8 characters and contain a letter and number"
                )
                return

            if new_password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                return

            salt = secrets.token_hex(16)
            password_hash = hash_password(new_password, salt)

            with connect_db() as conn:
                conn.execute("""
                    UPDATE authentication
                    SET password_hash = ?, salt = ?
                    WHERE user_id = (
                        SELECT user_id FROM users WHERE username = ?
                    )
                """, (password_hash, salt, username))

            generated_otp = None

            messagebox.showinfo(
                "Success",
                "Password reset successfully!"
            )

            reset_window.destroy()

        tk.Button(
            reset_window,
            text="Send OTP",
            command=request_otp
        ).pack(pady=10)

        tk.Button(
            reset_window,
            text="Reset Password",
            command=reset_password
        ).pack(pady=10)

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

    def toggle_login_password():
        if password_entry.cget("show") == "*":
            password_entry.config(show="")
            show_password_button.config(text="Hide Password")
        else:
            password_entry.config(show="*")
            show_password_button.config(text="Show Password")

    show_password_button = tk.Button(
        root,
        text="Show Password",
        command=toggle_login_password
    )
    show_password_button.pack()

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

    tk.Button(
    root,
    text="Forgot Password",
    command=reset_password_gui
).pack(pady=5)

    root.mainloop()


if __name__ == "__main__":
    login_gui()