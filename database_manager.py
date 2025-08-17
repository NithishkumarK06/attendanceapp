# database_manager.py

import sqlite3

DATABASE_NAME = 'admin.db'

def connect():
    """Connects to the database."""
    return sqlite3.connect(DATABASE_NAME)

def create_tables():
    """Initializes the database schema with all necessary tables."""
    conn = connect()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            admin_id TEXT PRIMARY KEY,
            name TEXT,
            phone TEXT,
            email TEXT,
            password TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            emp_id TEXT PRIMARY KEY,
            name TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            blood_group TEXT,
            password TEXT
        )
    ''')

    # ATTENTION: latitude and longitude removed
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            address TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT
        )
    ''')
    
    # ATTENTION: Check-in and check-out coordinates have been removed.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            mill_name TEXT,
            project TEXT,
            checkin_time TEXT,
            checkin_photo TEXT,
            checkout_time TEXT,
            checkout_summary TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS allowances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            amount REAL,
            reason TEXT,
            date TEXT,
            description TEXT,
            attachment TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            content TEXT,
            date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            request_type TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')
    
    cursor.execute("SELECT admin_id FROM admins WHERE admin_id = 'admin'")
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO admins (admin_id, name, phone, email, password) VALUES (?, ?, ?, ?, ?)",
                       ('admin', 'Admin User', '1234567890', 'admin@example.com', 'admin123'))
    
    cursor.execute("SELECT id FROM mills LIMIT 1")
    if cursor.fetchone() is None:
        # ATTENTION: latitude and longitude removed
        cursor.execute("INSERT INTO mills (name, address) VALUES (?, ?)",
                       ('Example Mill', '123 Test Street, Test City'))
    
    conn.commit()
    conn.close()

create_tables()