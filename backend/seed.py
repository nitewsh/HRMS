import sqlite3

conn = sqlite3.connect("hr_system.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY,
    name TEXT,
    role TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS managers (
    manager_id INTEGER PRIMARY KEY,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    manager_id INTEGER,
    description TEXT,
    status TEXT,
    rating INTEGER,
    manager_comment TEXT,
    created_at TEXT
)
""")

conn.commit()
