import sqlite3
from datetime import datetime

DATABASE_NAME = 'admin.db'

def create_tables():
    conn = sqlite3.connect(DATABASE_NAME)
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

    cursor.execute('''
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


    cursor.execute('''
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

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            content TEXT,
            created_at TEXT,
            date TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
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

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            request_type TEXT,
            status TEXT
        )
    ''')
    try:
        cursor.execute("ALTER TABLE allowances RENAME COLUMN discription TO description")
        conn.commit()
    except sqlite3.OperationalError as e:
        # This error is expected if the column has already been renamed
        # The message will likely be "no such column: discription"
        # Or, if the new column name already exists, it will be a different error.
        print(f"Column rename failed, likely because it already exists: {e}")
        pass
    conn.commit()
    conn.close()

def add_admin(admin_id, name, phone, email, password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO admins (admin_id, name, phone, email, password) VALUES (?, ?, ?, ?, ?)",
                   (admin_id, name, phone, email, password))
    conn.commit()
    conn.close()

def get_admin_by_id_or_name(login_input):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins WHERE admin_id = ? OR name = ?", (login_input, login_input))
    admin = cursor.fetchone()
    conn.close()
    return admin

def update_admin_password(admin_id, new_password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE admins SET password = ? WHERE admin_id = ?", (new_password, admin_id))
    conn.commit()
    conn.close()

def add_user(emp_id, name, phone, email, address, blood_group, password):
    # Fix types
    emp_id = str(emp_id)
    name = str(name)
    phone = str(phone)
    email = str(email)
    address = str(address)
    blood_group = str(blood_group) if blood_group is not None else ''
    password = str(password)

    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (emp_id, name, phone, email, address, blood_group, password)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (emp_id, name, phone, email, address, blood_group, password))
    conn.commit()
    conn.close()


def get_user(emp_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE emp_id = ?", (emp_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def update_user(emp_id, name, phone, email, address, blood_group, password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET name = ?, phone = ?, email = ?, address = ?, blood_group = ?, password = ? WHERE emp_id = ?",
                   (name, phone, email, address, blood_group, password, emp_id))
    conn.commit()
    conn.close()

def delete_user(emp_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE emp_id = ?", (emp_id,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def get_all_admins():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins")
    admins = cursor.fetchall()
    conn.close()
    return admins

def update_admin(admin_id, name, phone, email, password):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE admins SET name = ?, phone = ?, email = ?, password = ? WHERE admin_id = ?",
                   (name, phone, email, password, admin_id))
    conn.commit()
    conn.close()

def delete_admin(admin_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM admins WHERE admin_id = ?", (admin_id,))
    conn.commit()
    conn.close()

def get_all_attendance():
    """
    Retrieves all attendance records with user, mill, and project details.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            attendance.date,
            attendance.emp_id,
            users.name AS user_name,
            mills.name AS mill_name,
            projects.name AS project_name,
            attendance.checkin_time,
            attendance.checkout_time
        FROM attendance
        JOIN users ON attendance.emp_id = users.emp_id
        JOIN mills ON attendance.mill_name = mills.name
        LEFT JOIN projects ON attendance.project = projects.name
        ORDER BY attendance.date DESC, users.name ASC
    ''')
    records = cursor.fetchall()
    conn.close()
    return records

def filter_attendance(date, emp_id, project, mill_name):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    query = "SELECT * FROM attendance WHERE 1=1"
    params = []
    if date:
        query += " AND date LIKE ?"
        params.append(f"%{date}%")
    if emp_id:
        query += " AND emp_id LIKE ?"
        params.append(f"%{emp_id}%")
    if project:
        query += " AND project LIKE ?"
        params.append(f"%{project}%")
    if mill_name:
        query += " AND mill_name LIKE ?"
        params.append(f"%{mill_name}%")

    cursor.execute(query, params)
    attendance = cursor.fetchall()
    conn.close()
    return attendance
import sqlite3
# Assuming DATABASE_NAME is defined elsewhere
# Assuming connect() is a function that creates a connection

def get_all_allowances():
    """Retrieves all allowances from the database."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT a.*, u.name FROM allowances a JOIN users u ON a.emp_id = u.emp_id")
    allowances = cursor.fetchall()
    conn.close()
    return allowances

def get_pending_allowance_requests():
    """Retrieves all pending allowance requests."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, emp_id, amount, date, description, attachment, status FROM allowances WHERE status = 'pending'"
    )
    requests = cursor.fetchall()
    conn.close()
    return requests

def filter_allowances(emp_id=None, name=None):
    """Filters allowances by emp_id and user name using a single, efficient query."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    query = "SELECT a.*, u.name FROM allowances a JOIN users u ON a.emp_id = u.emp_id WHERE 1=1"
    params = []
    
    if emp_id:
        query += " AND a.emp_id LIKE ?"
        params.append(f"%{emp_id}%")
    
    if name:
        query += " AND u.name LIKE ?"
        params.append(f"%{name}%")
        
    cursor.execute(query, params)
    allowances = cursor.fetchall()
    conn.close()
    return allowances

def get_allowance(allowance_id):
    """Retrieves a single allowance and the user's name by its ID."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT a.*, u.name FROM allowances a JOIN users u ON a.emp_id = u.emp_id WHERE a.id = ?", (allowance_id,))
    allowance = cursor.fetchone()
    conn.close()
    return allowance

def update_allowance(allowance_id, date, emp_id, amount, description, attachment, status):
    """Updates an existing allowance record."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE allowances SET date = ?, emp_id = ?, amount = ?, description = ?, attachment = ?, status = ? WHERE id = ?",
                   (date, emp_id, amount, description, attachment, status, allowance_id))
    conn.commit()
    conn.close()
    
def update_allowance_status(allowance_id, status):
    """Updates the status of a specific allowance request."""
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE allowances SET status = ? WHERE id = ?",
        (status, allowance_id)
    )
    conn.commit()
    conn.close()

def delete_allowance(allowance_id):
    """Deletes an allowance record."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM allowances WHERE id = ?", (allowance_id,))
    conn.commit()
    conn.close()
    
def get_emp_id_by_allowance_id(allowance_id):
    """Retrieves the emp_id for a given allowance ID."""
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT emp_id FROM allowances WHERE id = ?",
        (allowance_id,)
    )
    result = cursor.fetchone()
    conn.close()
    if result:
        return result[0]
    return None

def send_message_to_user(emp_id, content):
    """Sends a message to a specific user."""
    conn = connect()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO messages (emp_id, content, created_at, is_read) VALUES (?, ?, ?, ?)",
        (emp_id, content, now, 0)
    )
    conn.commit()
    conn.close()
    
def add_message(emp_id, content):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    # Corrected the syntax and column name. Assuming sender is the emp_id.
    cursor.execute("INSERT INTO messages (emp_id, content) VALUES (?, ?)",
                   (emp_id, content))
    conn.commit()
    conn.close()

def get_all_messages():
    """Retrieves all messages from the database."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    # This query seems correct, but ensure all message-creation functions
    # insert a value into the 'created_at' column to avoid errors.
    cursor.execute("SELECT id, emp_id, content, created_at FROM messages ORDER BY created_at DESC")
    messages = cursor.fetchall()
    conn.close()
    return messages

def get_all_user_ids():
    """Retrieves all user IDs from the database."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT emp_id FROM users")
    emp_ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return emp_ids

def send_message_to_all_users(content):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    emp_ids = get_all_user_ids()

    for emp_id in emp_ids:
        cursor.execute(
            "INSERT INTO messages (emp_id, content, created_at, is_read) VALUES (?, ?, ?, ?)",
            (emp_id, content, created_at, 0)
        )
    # The commit and close calls must be outside the loop
    conn.commit()
    conn.close()
    

def add_mill(name, address):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO mills (name, address) VALUES (?, ?)", (name, address))
    conn.commit()
    conn.close()

def get_all_mills():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mills")
    mills = cursor.fetchall()
    conn.close()
    return mills

def get_mill(mill_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mills WHERE id = ?", (mill_id,))
    mill = cursor.fetchone()
    conn.close()
    return mill

def update_mill(mill_id, name, address):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE mills SET name = ?, address = ? WHERE id = ?",
                   (name, address, mill_id))
    conn.commit()
    conn.close()

def delete_mill(mill_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mills WHERE id = ?", (mill_id,))
    conn.commit()
    conn.close()


def add_project(name, description):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO projects (name, description) VALUES (?, ?)", (name, description))
    conn.commit()
    conn.close()

def get_all_projects():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects")
    projects = cursor.fetchall()
    conn.close()
    return projects

def get_project(project_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    project = cursor.fetchone()
    conn.close()
    return project

def update_project(project_id, name, description):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE projects SET name = ?, description = ? WHERE id = ?",
                   (name, description, project_id))
    conn.commit()
    conn.close()

def delete_project(project_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()

def get_pending_requests():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM requests WHERE status = 'pending'")
    requests = cursor.fetchall()
    conn.close()
    return requests

def approve_request(request_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE requests SET status = 'approved' WHERE id = ?", (request_id,))
    conn.commit()
    conn.close()

def decline_request(request_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE requests SET status = 'declined' WHERE id = ?", (request_id,))
    conn.commit()
    conn.close()
    
def connect():
    return sqlite3.connect(DATABASE_NAME)

def reset_checkin(emp_id, date):
    """
    Deletes the attendance record for a specific user on a specific date.
    """
    # Use the local connect() function to get the connection
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        DELETE FROM attendance
        WHERE emp_id = ? AND date = ?
    ''', (emp_id, date))
    
    conn.commit()
    rows_deleted = cursor.rowcount
    conn.close()
    
    return rows_deleted