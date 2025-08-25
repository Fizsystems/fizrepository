r"""
FIZ Library Manager — Tkinter + SQLite (Windows-friendly, EXE-ready)

- Stores its database in %LOCALAPPDATA%/FizLibrary/library.db so your data survives app updates.
- Safe to package with PyInstaller (--onefile --windowed).
- Excel import/export works if pandas + openpyxl are installed; otherwise the UI shows a helpful message.
- Default admin: username = admin, password = admin123

Note: For a simple, dependency-free build, passwords are stored in plain text inside SQLite.
If you need hashing later, switch to bcrypt (adds a dependency) or at least hashlib.
"""

import os
import sys
import shutil
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox as mb, simpledialog, filedialog

# ---------------- Windows UI nicety: High-DPI awareness (optional) ----------------
try:
    import ctypes  # type: ignore
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Per-monitor DPI awareness
except Exception:
    pass

# ---------------- App constants & paths ----------------
APP_DIR_NAME = "FizLibrary"
DB_FILE_NAME = "library.db"
SEED_DB_NAME = "seed_library.db"  # optional file you can ship next to the script/exe


def get_appdata_dir() -> str:
    """Return a user-writable app data folder, creating it if missing."""
    base = os.getenv("LOCALAPPDATA") or os.path.expanduser("~")
    appdir = os.path.join(base, APP_DIR_NAME)
    os.makedirs(appdir, exist_ok=True)
    return appdir


def get_db_path() -> str:
    """Persistent DB path outside any PyInstaller temp folder."""
    return os.path.join(get_appdata_dir(), DB_FILE_NAME)


def maybe_seed_db(persistent_db_path: str) -> None:
    """If no DB exists yet, copy a seed DB named SEED_DB_NAME from alongside the script/exe."""
    if os.path.exists(persistent_db_path):
        return
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    seed_path = os.path.join(base_path, SEED_DB_NAME)
    if os.path.exists(seed_path):
        try:
            shutil.copy2(seed_path, persistent_db_path)
            return
        except Exception:
            # If copy fails, fall back to creating a fresh DB
            pass


# ---------------- Database setup & migration ----------------
DB_PATH = get_db_path()
maybe_seed_db(DB_PATH)
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Users table
cur.execute(
    """
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    role     TEXT DEFAULT 'user'
)
"""
)
conn.commit()

# Ensure role column exists (migration for older DBs)
cur.execute("PRAGMA table_info(users)")
cols = [r[1] for r in cur.fetchall()]
if "role" not in cols:
    try:
        cur.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
        conn.commit()
    except Exception:
        pass

# Library table
cur.execute(
    """
CREATE TABLE IF NOT EXISTS Library (
    BookName     TEXT NOT NULL,
    BookID       TEXT PRIMARY KEY,
    AuthorName   TEXT,
    Status       TEXT,
    IssuerCardID TEXT
)
"""
)
conn.commit()

# Ensure at least one admin user exists
cur.execute("SELECT COUNT(1) FROM users")
if (cur.fetchone() or [0])[0] == 0:
    cur.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ("admin", "admin123", "admin"),
    )
    conn.commit()
else:
    cur.execute("UPDATE users SET role = COALESCE(role, 'user')")
    conn.commit()
    cur.execute("SELECT COUNT(1) FROM users WHERE role='admin'")
    if (cur.fetchone() or [0])[0] == 0:
        cur.execute(
            "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "admin123", "admin"),
        )
        conn.commit()


# ---------------- Login UI ----------------

def show_login() -> None:
    login = tk.Tk()
    login.title("Login - Library Management")
    login.geometry("380x240")
    login.resizable(False, False)

    tk.Label(login, text="FIZ Library Mgst System", font=("Segoe UI", 14, "bold")).pack(pady=(12, 8))

    tk.Label(login, text="Username:").pack(anchor="w", padx=20)
    user_var = tk.StringVar()
    user_entry = tk.Entry(login, textvariable=user_var)
    user_entry.pack(fill="x", padx=20)

    tk.Label(login, text="Password:").pack(anchor="w", padx=20, pady=(8, 0))
    pass_var = tk.StringVar()
    pass_entry = tk.Entry(login, textvariable=pass_var, show="*")
    pass_entry.pack(fill="x", padx=20)

    def attempt_login() -> None:
        username = user_var.get().strip()
        password = pass_var.get().strip()
        if not username or not password:
            mb.showerror("Login", "Please enter username and password", parent=login)
            return
        cur.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        if not row:
            mb.showerror("Login Failed", "Invalid username or password", parent=login)
            return
        role = row[0] or "user"
        login.destroy()
        open_main_window(username, role)

    btns = tk.Frame(login)
    btns.pack(pady=12)
    tk.Button(btns, text="Login", width=12, command=attempt_login).grid(row=0, column=0, padx=6)
    tk.Button(btns, text="Quit", width=12, command=lambda: (conn.close(), login.destroy())).grid(row=0, column=1, padx=6)

    user_entry.focus_set()
    login.mainloop()


# ---------------- Main App UI ----------------

def open_main_window(current_user: str, current_role: str) -> None:
    app = tk.Tk()
    app.title(f"FIZ Library - Logged in as: {current_user} ({current_role})")
    app.geometry("1000x700")
    app.minsize(900, 600)

    # State
    bk_name = tk.StringVar()
    bk_id = tk.StringVar()
    author = tk.StringVar()
    status = tk.StringVar(value="Available")
    issuer = tk.StringVar()
    search_var = tk.StringVar()

    # Tree will be created later; define placeholder for type hints
    tree: ttk.Treeview

    # ---------------- helpers ----------------
    def refresh_tree(rows=None) -> None:
        for iid in tree.get_children():
            tree.delete(iid)
        if rows is None:
            cur.execute("SELECT BookName, BookID, AuthorName, Status, IssuerCardID FROM Library")
            rows = cur.fetchall()
        for r in rows:
            tree.insert("", "end", values=r)

    def clear_fields() -> None:
        bk_name.set("")
        bk_id.set("")
        author.set("")
        status.set("Available")
        issuer.set("")
        try:
            bk_id_entry.config(state="normal")
        except Exception:
            pass

    # ---------------- book ops ----------------
    def add_book() -> None:
        if not bk_name.get().strip() or not bk_id.get().strip() or not author.get().strip():
            mb.showerror("Input", "Book Name, Book ID and Author are required.")
            return
        try:
            cur.execute(
                "INSERT INTO Library (BookName, BookID, AuthorName, Status, IssuerCardID) VALUES (?, ?, ?, ?, ?)",
                (
                    bk_name.get().strip(),
                    bk_id.get().strip(),
                    author.get().strip(),
                    status.get().strip(),
                    issuer.get().strip(),
                ),
            )
            conn.commit()
            mb.showinfo("Added", "Book added successfully.")
            clear_fields()
            refresh_tree()
        except sqlite3.IntegrityError:
            mb.showerror("Error", "BookID already exists.")

    def view_selected(event=None) -> None:
        sel = tree.focus()
        if not sel:
            return
        vals = tree.item(sel).get("values") or []
        if not vals:
            return
        bk_name.set(vals[0])
        bk_id.set(vals[1])
        author.set(vals[2])
        status.set(vals[3])
        issuer.set(vals[4])
        bk_id_entry.config(state="disabled")

    def update_book() -> None:
        if not bk_id.get().strip():
            mb.showerror("Error", "Load a book to update (double-click it).")
            return
        cur.execute(
            "UPDATE Library SET BookName=?, AuthorName=?, Status=?, IssuerCardID=? WHERE BookID=?",
            (
                bk_name.get().strip(),
                author.get().strip(),
                status.get().strip(),
                issuer.get().strip(),
                bk_id.get().strip(),
            ),
        )
        conn.commit()
        mb.showinfo("Updated", "Book updated.")
        clear_fields()
        refresh_tree()

    def delete_book() -> None:
        if current_role != "admin":
            mb.showerror("Permission", "Only admin can delete books.")
            return
        sel = tree.focus()
        if not sel:
            mb.showerror("Select", "Select a record to delete.")
            return
        vals = tree.item(sel).get("values") or []
        if not vals:
            return
        if not mb.askyesno("Confirm Delete", f"Delete book '{vals[0]}' (ID: {vals[1]})?"):
            return
        cur.execute("DELETE FROM Library WHERE BookID=?", (vals[1],))
        conn.commit()
        mb.showinfo("Deleted", "Book deleted.")
        clear_fields()
        refresh_tree()

    def search_books() -> None:
        kw = search_var.get().strip()
        if not kw:
            refresh_tree()
            return
        like = f"%{kw}%"
        cur.execute(
            (
                "SELECT BookName, BookID, AuthorName, Status, IssuerCardID "
                "FROM Library WHERE BookName LIKE ? OR BookID LIKE ? OR AuthorName LIKE ?"
            ),
            (like, like, like),
        )
        refresh_tree(cur.fetchall())

    # ---------------- import/export ----------------
    def import_from_excel() -> None:
        try:
            import pandas as pd  # type: ignore
        except Exception:
            mb.showerror("Dependency", "pandas required for import. Install with: pip install pandas openpyxl")
            return
        f = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel", "*.xlsx;*.xls")])
        if not f:
            return
        try:
            df = pd.read_excel(f, engine="openpyxl")
        except Exception as e:
            mb.showerror("Read error", f"Failed to read Excel: {e}")
            return
        # tolerant column mapping
        mapping = {}
        for col in df.columns:
            key = str(col).strip().lower().replace(" ", "")
            if key in ("bookname", "title", "name"):
                mapping[col] = "BookName"
            elif key in ("bookid", "id"):
                mapping[col] = "BookID"
            elif key in ("author", "authorname", "writer"):
                mapping[col] = "AuthorName"
            elif key in ("status",):
                mapping[col] = "Status"
            elif key in ("issuercardid", "cardid", "issuer"):
                mapping[col] = "IssuerCardID"
        inserted = 0
        skipped = 0
        for _, row in df.iterrows():
            try:
                bn = (
                    str([row[c] for c in df.columns if mapping.get(c) == "BookName"][0]).strip()
                    if any(mapping.get(c) == "BookName" for c in df.columns)
                    else ""
                )
                bid = (
                    str([row[c] for c in df.columns if mapping.get(c) == "BookID"][0]).strip()
                    if any(mapping.get(c) == "BookID" for c in df.columns)
                    else ""
                )
                an = (
                    str([row[c] for c in df.columns if mapping.get(c) == "AuthorName"][0]).strip()
                    if any(mapping.get(c) == "AuthorName" for c in df.columns)
                    else ""
                )
                st = (
                    str([row[c] for c in df.columns if mapping.get(c) == "Status"][0]).strip()
                    if any(mapping.get(c) == "Status" for c in df.columns)
                    else "Available"
                )
                ic = (
                    str([row[c] for c in df.columns if mapping.get(c) == "IssuerCardID"][0]).strip()
                    if any(mapping.get(c) == "IssuerCardID" for c in df.columns)
                    else ""
                )
            except Exception:
                continue
            if not bn or not bid or not an:
                continue
            try:
                cur.execute(
                    "INSERT INTO Library (BookName, BookID, AuthorName, Status, IssuerCardID) VALUES (?, ?, ?, ?, ?)",
                    (bn, bid, an, st or "Available", ic),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                skipped += 1
        conn.commit()
        mb.showinfo("Import", f"Inserted: {inserted}\nSkipped (duplicates): {skipped}")
        refresh_tree()

    def export_to_excel() -> None:
        try:
            import pandas as pd  # type: ignore
        except Exception:
            mb.showerror("Dependency", "pandas required for export. Install with: pip install pandas openpyxl")
            return
        cur.execute("SELECT BookName, BookID, AuthorName, Status, IssuerCardID FROM Library")
        rows = cur.fetchall()
        if not rows:
            mb.showinfo("Export", "No rows to export.")
            return
        df = pd.DataFrame(rows, columns=["BookName", "BookID", "AuthorName", "Status", "IssuerCardID"])
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        df.to_excel(path, index=False)
        mb.showinfo("Export", f"Saved to {path}")

    # ---------------- user management (admin only) ----------------
    def add_user() -> None:
        if current_role != "admin":
            mb.showerror("Permission", "Only admin can add users.")
            return
        uname = simpledialog.askstring("New user", "Enter username:", parent=app)
        if not uname:
            return
        pwd = simpledialog.askstring("New user", "Enter password:", show="*", parent=app)
        if pwd is None:
            return
        role_in = simpledialog.askstring("New user", "Role (admin/user):", parent=app)
        if role_in not in ("admin", "user"):
            mb.showerror("Invalid role", "Role must be 'admin' or 'user'.")
            return
        try:
            cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (uname.strip(), pwd.strip(), role_in))
            conn.commit()
            mb.showinfo("User added", f"User '{uname}' added.")
        except sqlite3.IntegrityError:
            mb.showerror("Exists", "Username already exists.")

    def delete_user() -> None:
        if current_role != "admin":
            mb.showerror("Permission", "Only admin can delete users.")
            return
        uname = simpledialog.askstring("Delete user", "Enter username to delete:", parent=app)
        if not uname:
            return
        if uname == current_user:
            mb.showerror("Forbidden", "You cannot delete your own account while logged in.")
            return
        cur.execute("SELECT COUNT(1) FROM users WHERE username=?", (uname,))
        if (cur.fetchone() or [0])[0] == 0:
            mb.showerror("Not found", "User not found.")
            return
        if not mb.askyesno("Confirm", f"Delete user '{uname}'?"):
            return
        cur.execute("DELETE FROM users WHERE username=?", (uname,))
        conn.commit()
        mb.showinfo("Deleted", f"User '{uname}' deleted.")

    def reset_password() -> None:
        if current_role != "admin":
            mb.showerror("Permission", "Only admin can reset passwords.")
            return
        uname = simpledialog.askstring("Reset password", "Enter username to reset password:", parent=app)
        if not uname:
            return
        cur.execute("SELECT COUNT(1) FROM users WHERE username=?", (uname,))
        if (cur.fetchone() or [0])[0] == 0:
            mb.showerror("Not found", "User not found.")
            return
        newpwd = simpledialog.askstring("Reset password", f"Enter new password for '{uname}':", show="*", parent=app)
        if newpwd is None:
            return
        cur.execute("UPDATE users SET password=? WHERE username=?", (newpwd, uname))
        conn.commit()
        mb.showinfo("Reset", f"Password for '{uname}' updated.")

    # ---------------- layout ----------------
    top = tk.Frame(app)
    top.pack(fill="x", padx=10, pady=8)

    left = tk.LabelFrame(top, text="Book Details", padx=8, pady=8)
    left.pack(side="left", fill="both", expand=False)

    tk.Label(left, text="Book Name").grid(row=0, column=0, sticky="w")
    bk_name_entry = tk.Entry(left, textvariable=bk_name, width=40)
    bk_name_entry.grid(row=0, column=1, pady=4)

    tk.Label(left, text="Book ID").grid(row=1, column=0, sticky="w")
    bk_id_entry = tk.Entry(left, textvariable=bk_id, width=40)
    bk_id_entry.grid(row=1, column=1, pady=4)

    tk.Label(left, text="Author").grid(row=2, column=0, sticky="w")
    tk.Entry(left, textvariable=author, width=40).grid(row=2, column=1, pady=4)

    tk.Label(left, text="Status").grid(row=3, column=0, sticky="w")
    ttk.Combobox(left, textvariable=status, values=["Available", "Issued"], width=37).grid(row=3, column=1, pady=4)

    tk.Label(left, text="Issuer Card ID").grid(row=4, column=0, sticky="w")
    tk.Entry(left, textvariable=issuer, width=40).grid(row=4, column=1, pady=4)

    btn_row = tk.Frame(left)
    btn_row.grid(row=5, column=0, columnspan=2, pady=(8, 0))
    tk.Button(btn_row, text="Add", width=10, command=add_book).grid(row=0, column=0, padx=4)
    tk.Button(btn_row, text="Update", width=10, command=update_book).grid(row=0, column=1, padx=4)
    tk.Button(btn_row, text="Delete", width=10, command=delete_book).grid(row=0, column=2, padx=4)
    tk.Button(btn_row, text="Clear", width=10, command=clear_fields).grid(row=0, column=3, padx=4)

    right = tk.LabelFrame(top, text="Search / Users / Import-Export", padx=8, pady=8)
    right.pack(side="left", fill="both", expand=True, padx=(10, 0))

    tk.Label(right, text="Search (name / id / author)").grid(row=0, column=0, sticky="w")
    tk.Entry(right, textvariable=search_var, width=40).grid(row=1, column=0, pady=4, sticky="w")
    tk.Button(right, text="Search", width=12, command=search_books).grid(row=1, column=1, padx=6)
    tk.Button(right, text="Reset", width=12, command=refresh_tree).grid(row=1, column=2, padx=6)

    user_btns = tk.Frame(right)
    user_btns.grid(row=2, column=0, columnspan=3, pady=(8, 0), sticky="w")
    tk.Button(user_btns, text="Add User", width=12, command=add_user).grid(row=0, column=0, padx=4)
    tk.Button(user_btns, text="Delete User", width=12, command=delete_user).grid(row=0, column=1, padx=4)
    tk.Button(user_btns, text="Reset User Password", width=18, command=reset_password).grid(row=0, column=2, padx=4)

    tk.Button(right, text="Import Excel", width=12, command=import_from_excel).grid(row=3, column=0, pady=(10, 0))
    tk.Button(right, text="Export Excel", width=12, command=export_to_excel).grid(row=3, column=1, pady=(10, 0))
    tk.Button(right, text="Quit", width=12, command=lambda: (conn.close(), app.destroy())).grid(row=3, column=2, pady=(10, 0))

    # Treeview
    tree_frame = tk.Frame(app)
    tree_frame.pack(fill="both", expand=True, padx=10, pady=(6, 10))
    cols = ("BookName", "BookID", "AuthorName", "Status", "IssuerCardID")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=320 if c == "BookName" else 140, anchor=("w" if c == "BookName" else "center"))
    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    tree.bind("<Double-1>", view_selected)

    # initial load
    refresh_tree()

    app.mainloop()


# ---------------- Entry point ----------------
if __name__ == "__main__":
    show_login()
