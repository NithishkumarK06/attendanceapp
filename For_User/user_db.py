# user_db.py
import sqlite3
from datetime import datetime

DB = "admin.db"

def connect():
    return sqlite3.connect(DB)

def init_db():
    conn = connect()
    c = conn.cursor()

    # If admin already has users/mills/messages tables, these CREATE IF NOT EXISTS will be no-op.
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        emp_id TEXT PRIMARY KEY,
        name TEXT,
        password TEXT,
        phone TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS mills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        address TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT,
        message TEXT,
        created_at TEXT DEFAULT (datetime('now','localtime'))
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT,
        name TEXT,
        date TEXT,
        mill_name TEXT,
        project TEXT,
        checkin_time TEXT,
        captured_path TEXT,
        checkout_time TEXT,
        checkout_summary TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS allowances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date Text,
        emp_id TEXT,
        amount TEXT,
        description TEXT,
        attachment TEXT,
        status TEXT DEFAULT 'pending'
    )
    ''')
    conn.commit()
    conn.close()
# Initialize (safe to call multiple times)
init_db()

# ---------------- User APIs ----------------

def get_user_by_emp_or_name(identifier):
    """Return (emp_id, name, password, phone) or None"""
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT emp_id, name, password, phone FROM users WHERE emp_id=? OR name=?", (identifier, identifier))
    row = cur.fetchone()
    conn.close()
    return row

def update_user_password(identifier, new_password):
    """Update password using emp_id or name. Returns number of rows affected."""
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE users SET password=? WHERE emp_id=? OR name=?", (new_password, identifier, identifier))
    conn.commit()
    rc = cur.rowcount
    conn.close()
    return rc

def get_mills():
    """Return list of (name, address)"""
    conn = connect()
    cur = conn.cursor()
    # If admin used a different table name, this call will still try 'mills'.
    cur.execute("SELECT name, address FROM mills ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return rows

def get_projects():
    """
    Retrieves all projects from the projects table.
    """
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT id, name, description FROM projects ORDER BY name")
    projects = cur.fetchall()
    conn.close()
    return projects

def add_attendance_checkin(emp_id, name, date, mill_name, project, checkin_time, captured_path=None):
    conn = connect()
    cur = conn.cursor()
    # ATTENTION: 'name' column added to INSERT query
    cur.execute('''
        INSERT INTO attendance (emp_id, name, date, mill_name, project, checkin_time, captured_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (emp_id, name, date, mill_name, project, checkin_time, captured_path))
    conn.commit()
    last = cur.lastrowid
    conn.close()
    return last

def get_last_checkin_for_user(emp_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT id, checkin_time FROM attendance WHERE emp_id=? ORDER BY checkin_time DESC LIMIT 1", (emp_id,))
    row = cur.fetchone()
    conn.close()
    return row  # (id, checkin_time) or None

def update_attendance_checkout(att_id, checkout_time, summary):
    conn = connect()
    cur = conn.cursor()
    cur.execute('''
        UPDATE attendance SET checkout_time=?, checkout_summary=?, WHERE id=?
    ''', (checkout_time, summary, att_id))
    conn.commit()
    rc = cur.rowcount
    conn.close()
    return rc

def get_attendance_for_user(emp_id, start_date=None, end_date=None, mill_name=None):
    conn = connect()
    cur = conn.cursor()
    query = "SELECT id, mill_name, project, checkin_time, checkout_time, captured_path FROM attendance WHERE emp_id=?"
    params = [emp_id]
    if mill_name:
        query += " AND mill_name=?"
        params.append(mill_name)
    if start_date:
        query += " AND date(checkin_time) >= date(?)"
        params.append(start_date)
    if end_date:
        query += " AND date(checkin_time) <= date(?)"
        params.append(end_date)
    query += " ORDER BY checkin_time DESC"
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    conn.close()
    return rows

def add_allowance_request(emp_id, date, amount, description, attachment, status):
    conn = connect()
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO allowances (date, emp_id, amount, description, attachment, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (date, emp_id, amount, description, attachment, status))
    conn.commit()
    last = cur.lastrowid
    conn.close()
    return last

def get_messages_for_user(emp_id):
    """Retrieves all messages for a specific employee."""
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT content, created_at FROM messages WHERE emp_id=? ORDER BY created_at DESC", (emp_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def add_message_for_user(emp_id, message_content):
    """Sends a message to a specific user."""
    conn = connect()
    cur = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        "INSERT INTO messages (emp_id, content, created_at, is_read) VALUES (?, ?, ?, ?)",
        (emp_id, message_content, created_at, 0)
    )
    conn.commit()
    conn.close()

def mark_all_messages_as_read(emp_id):
    """Marks all messages for a user as read."""
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE messages SET is_read=1 WHERE emp_id=?", (emp_id,))
    conn.commit()
    conn.close()

def get_unread_message_count(emp_id):
    """Counts the number of unread messages for a user."""
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM messages WHERE emp_id=? AND is_read=0", (emp_id,))
    count = cur.fetchone()[0]
    conn.close()
    return count