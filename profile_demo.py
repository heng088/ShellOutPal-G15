from pathlib import Path
from contextlib import contextmanager
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from auth import change_password

# Database connection
DB_PATH = Path(__file__).resolve().parent / "shelloutpal.db"

def connect_db():
    return sqlite3.connect(DB_PATH)

@contextmanager
def database_connection():
    conn = connect_db()
    try:
        with conn:
            yield conn
    finally:
        conn.close()


# Create database table
def setup_database():
    with database_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                email TEXT,
                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]

        if "email" not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")


selected_user_id = None

# Create profile
def create_profile():
    username = username_entry.get().strip()
    fullname = fullname_entry.get().strip()

    if not username or not fullname:
        messagebox.showwarning(
            "Warning", "Please fill in all fields."
        )
        return

    if len(username) > 30:
        messagebox.showwarning(
            "Warning",
            "Username cannot exceed 30 characters."
        )
        return

    if len(fullname) > 50:
        messagebox.showwarning(
            "Warning",
            "Full Name cannot exceed 50 characters."
        )
        return

    try:
        with database_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO users (username, full_name, created_at)
                VALUES (?, ?, ?)
            """, (username, fullname, datetime.now().isoformat()))

        messagebox.showinfo("Success", "Profile created!")
        refresh_profiles()
        clear_fields()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Error", "Username already exists!"
        )

# Display profiles
def refresh_profiles():
    for item in profile_table.get_children():
        profile_table.delete(item)

    with database_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, username, full_name
            FROM users
        """)

        profiles = cursor.fetchall()

    for profile in profiles:
        profile_table.insert("", "end", values=profile)


# Select profile
def select_profile(event=None):
    global selected_user_id

    selected = profile_table.selection()

    if not selected:
        return

    values = profile_table.item(selected[0], "values")

    selected_user_id = int(values[0])

    username_entry.delete(0, tk.END)
    username_entry.insert(0, values[1])

    fullname_entry.delete(0, tk.END)
    fullname_entry.insert(0, values[2])

def update_profile():
    if selected_user_id is None:
        messagebox.showwarning(
            "Warning",
            "Please select a profile first."
        )
        return

    username = username_entry.get().strip()
    fullname = fullname_entry.get().strip()

    if not username or not fullname:
        messagebox.showwarning(
            "Warning",
            "Please fill in all fields."
        )
        return

    if len(username) > 30:
        messagebox.showwarning(
            "Warning",
            "Username cannot exceed 30 characters."
        )
        return

    if len(fullname) > 50:
        messagebox.showwarning(
            "Warning",
            "Full Name cannot exceed 50 characters."
        )
        return
    
    try:
        with database_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE users
                SET username = ?, full_name = ?
                WHERE user_id = ?
            """, (username, fullname, selected_user_id))

        messagebox.showinfo(
            "Success",
            "Profile updated successfully!"
        )

        refresh_profiles()
        clear_fields()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Error",
            "Username already exists!"
        )


# Delete profile
def delete_profile():
    global selected_user_id

    if selected_user_id is None:
        messagebox.showwarning(
            "Warning",
            "Please select a profile first."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this profile?"
    )

    if not confirm:
        return

    with database_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM users WHERE user_id = ?",
            (selected_user_id,)
        )

    selected_user_id = None

    messagebox.showinfo(
        "Success",
        "Profile deleted successfully!"
    )

    refresh_profiles()
    clear_fields()

# Clear fields
def clear_fields():
    global selected_user_id

    selected_user_id = None

    username_entry.delete(0, tk.END)
    fullname_entry.delete(0, tk.END)

# Change Password GUI
def change_password_gui():
    if selected_user_id is None:
        messagebox.showwarning(
            "Warning",
            "Please select a profile first."
        )
        return

    username = username_entry.get().strip()

    password_window = tk.Toplevel(root)
    password_window.title("Change Password")
    password_window.geometry("350x300")

    tk.Label(
        password_window,
        text="Change Password",
        font=("Arial", 16)
    ).pack(pady=15)

    tk.Label(password_window, text="Old Password").pack()
    old_password_entry = tk.Entry(password_window, show="*")
    old_password_entry.pack()

    tk.Label(password_window, text="New Password").pack()
    new_password_entry = tk.Entry(password_window, show="*")
    new_password_entry.pack()

    tk.Label(password_window, text="Confirm New Password").pack()
    confirm_password_entry = tk.Entry(password_window, show="*")
    confirm_password_entry.pack()

    def toggle_password():
        if old_password_entry.cget("show") == "*":
            old_password_entry.config(show="")
            new_password_entry.config(show="")
            confirm_password_entry.config(show="")
            show_password_button.config(text="Hide Password")
        else:
            old_password_entry.config(show="*")
            new_password_entry.config(show="*")
            confirm_password_entry.config(show="*")
            show_password_button.config(text="Show Password")

    show_password_button = tk.Button(
        password_window,
        text="Show Password",
        command=toggle_password
    )
    show_password_button.pack(pady=5)

    def submit_change():
        old_password = old_password_entry.get()
        new_password = new_password_entry.get()
        confirm_password = confirm_password_entry.get()

        if not old_password or not new_password or not confirm_password:
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        if len(new_password) < 8:
            messagebox.showerror(
                "Error",
                "Password must be at least 8 characters long"
            )
            return

        if not any(char.isalpha() for char in new_password):
            messagebox.showerror(
                "Error",
                "Password must contain at least one letter"
            )
            return

        if not any(char.isdigit() for char in new_password):
            messagebox.showerror(
                "Error",
                "Password must contain at least one number"
            )
            return

        if new_password != confirm_password:
            messagebox.showerror("Error", "New passwords do not match.")
            return

        if change_password(username, old_password, new_password):
            messagebox.showinfo("Success", "Password changed successfully!")
            password_window.destroy()
        else:
            messagebox.showerror("Error", "Incorrect old password.")

    tk.Button(
        password_window,
        text="Change Password",
        command=submit_change
    ).pack(pady=15)

# Main window
setup_database()

root = tk.Tk()
root.title("ShellOutPal - Profile Management")
root.geometry("650x550")

tk.Label(
    root, text="ShellOutPal",
    font=("Arial", 24, "bold")
).pack(pady=15)

tk.Label(
    root, text="Personal Profile Management",
    font=("Arial", 12)
).pack()

# Input section
form = tk.LabelFrame(
    root, text="Create Profile", padx=15, pady=15
)
form.pack(padx=30, pady=20, fill="x")

tk.Label(form, text="Username:").grid(
    row=0, column=0, pady=8, sticky="w"
)

username_entry = tk.Entry(form, width=35)
username_entry.grid(row=0, column=1, padx=10)

tk.Label(form, text="Full Name:").grid(
    row=1, column=0, pady=8, sticky="w"
)

fullname_entry = tk.Entry(form, width=35)
fullname_entry.grid(row=1, column=1, padx=10)

# Create profile button
tk.Button(
    form, text="Create Profile",
    command=create_profile, width=18
).grid(row=2, column=1, pady=12, sticky="w")

# Update profile button
tk.Button(
    form,
    text="Update Profile",
    command=update_profile,
    width=18
).grid(row=3, column=1, pady=8, sticky="w")

# Delete profile button
tk.Button(
    form,
    text="Delete Profile",
    command=delete_profile,
    width=18
).grid(row=4, column=1, pady=8, sticky="w")

# Change Password button
tk.Button(
    form,
    text="Change Password",
    command=change_password_gui,
    width=18
).grid(row=5, column=1, pady=8, sticky="w")

# Profile display
table_frame = tk.LabelFrame(
    root, text="Registered Profiles", padx=10, pady=10
)

# Clear Fields Button
tk.Button(
    root,
    text="Clear Fields",
    command=clear_fields
).pack(side="bottom", pady=10)

table_frame.pack(padx=30, fill="both", expand=True)

profile_table = ttk.Treeview(
    table_frame,
    columns=("ID", "Username", "Full Name"),
    show="headings"
)

profile_table.heading("ID", text="User ID")
profile_table.heading("Username", text="Username")
profile_table.heading("Full Name", text="Full Name")

profile_table.column("ID", width=70)
profile_table.column("Username", width=180)
profile_table.column("Full Name", width=220)

profile_table.pack(fill="both", expand=True)

profile_table.bind(
    "<<TreeviewSelect>>", select_profile
)


refresh_profiles()

root.mainloop()


