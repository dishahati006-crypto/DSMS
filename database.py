import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

DB_PATH = Path(__file__).resolve().parent / "dsms.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            course TEXT NOT NULL,
            address TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS instructors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            license_no TEXT,
            experience INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_no TEXT NOT NULL UNIQUE,
            model TEXT NOT NULL,
            category TEXT NOT NULL,
            availability TEXT NOT NULL DEFAULT 'Available'
        );
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            instructor_id INTEGER NOT NULL,
            vehicle_id INTEGER NOT NULL,
            lesson_date TEXT NOT NULL,
            lesson_time TEXT NOT NULL,
            duration INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Scheduled',
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(instructor_id) REFERENCES instructors(id),
            FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            method TEXT NOT NULL,
            status TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        );
        """)

def _fetch(query, params=()):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]

def add_student(name, phone, email, course, address):
    with get_connection() as conn:
        conn.execute("INSERT INTO students(name,phone,email,course,address) VALUES(?,?,?,?,?)",
                     (name, phone, email, course, address))

def get_students():
    return _fetch("SELECT * FROM students ORDER BY id DESC")

def update_student(sid, name, phone, email, course, address):
    with get_connection() as conn:
        conn.execute("UPDATE students SET name=?,phone=?,email=?,course=?,address=? WHERE id=?",
                     (name, phone, email, course, address, sid))

def delete_student(sid):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id=?", (sid,))

def add_instructor(name, phone, license_no, experience):
    with get_connection() as conn:
        conn.execute("INSERT INTO instructors(name,phone,license_no,experience) VALUES(?,?,?,?)",
                     (name, phone, license_no, experience))

def get_instructors():
    return _fetch("SELECT * FROM instructors ORDER BY id DESC")

def update_instructor(iid, name, phone, license_no, experience):
    with get_connection() as conn:
        conn.execute("UPDATE instructors SET name=?,phone=?,license_no=?,experience=? WHERE id=?",
                     (name, phone, license_no, experience, iid))

def delete_instructor(iid):
    with get_connection() as conn:
        conn.execute("DELETE FROM instructors WHERE id=?", (iid,))

def add_vehicle(registration_no, model, category, availability):
    with get_connection() as conn:
        conn.execute("INSERT INTO vehicles(registration_no,model,category,availability) VALUES(?,?,?,?)",
                     (registration_no, model, category, availability))

def get_vehicles():
    return _fetch("SELECT * FROM vehicles ORDER BY id DESC")

def update_vehicle(vid, registration_no, model, category, availability):
    with get_connection() as conn:
        conn.execute("UPDATE vehicles SET registration_no=?,model=?,category=?,availability=? WHERE id=?",
                     (registration_no, model, category, availability, vid))

def delete_vehicle(vid):
    with get_connection() as conn:
        conn.execute("DELETE FROM vehicles WHERE id=?", (vid,))

def get_available_slots(student_id, instructor_id, vehicle_id, day, clock, duration):
    start = datetime.strptime(f"{day} {clock}", "%Y-%m-%d %H:%M")
    end = start + timedelta(minutes=int(duration))
    with get_connection() as conn:
        existing = conn.execute("""
            SELECT lesson_time, duration, instructor_id, vehicle_id
            FROM lessons
            WHERE lesson_date=? AND status='Scheduled'
              AND (instructor_id=? OR vehicle_id=?)
        """, (day, instructor_id, vehicle_id)).fetchall()
    for row in existing:
        old_start = datetime.strptime(f"{day} {row['lesson_time']}", "%Y-%m-%d %H:%M")
        old_end = old_start + timedelta(minutes=int(row["duration"]))
        if start < old_end and old_start < end:
            return False
    return True

def add_lesson(student_id, instructor_id, vehicle_id, lesson_date, lesson_time, duration):
    with get_connection() as conn:
        conn.execute("""INSERT INTO lessons
            (student_id,instructor_id,vehicle_id,lesson_date,lesson_time,duration)
            VALUES(?,?,?,?,?,?)""",
            (student_id, instructor_id, vehicle_id, lesson_date, lesson_time, duration))

def get_lessons():
    return _fetch("""
        SELECT l.id, s.name AS student, i.name AS instructor,
               v.registration_no AS vehicle, l.lesson_date, l.lesson_time,
               l.duration, l.status
        FROM lessons l
        JOIN students s ON s.id=l.student_id
        JOIN instructors i ON i.id=l.instructor_id
        JOIN vehicles v ON v.id=l.vehicle_id
        ORDER BY l.lesson_date DESC, l.lesson_time DESC
    """)

def update_lesson_status(lesson_id, status):
    with get_connection() as conn:
        conn.execute("UPDATE lessons SET status=? WHERE id=?", (status, lesson_id))

def add_payment(student_id, amount, method, status, payment_date, notes):
    with get_connection() as conn:
        conn.execute("""INSERT INTO payments(student_id,amount,method,status,payment_date,notes)
            VALUES(?,?,?,?,?,?)""",
            (student_id, amount, method, status, payment_date, notes))

def get_payments():
    return _fetch("""
        SELECT p.id, s.name AS student, p.amount, p.method,
               p.status, p.payment_date, p.notes
        FROM payments p JOIN students s ON s.id=p.student_id
        ORDER BY p.payment_date DESC
    """)

def dashboard_stats():
    with get_connection() as conn:
        count = lambda q: conn.execute(q).fetchone()[0]
        paid = conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Paid'").fetchone()[0]
        pending = conn.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Pending'").fetchone()[0]
        return {
            "students": count("SELECT COUNT(*) FROM students"),
            "instructors": count("SELECT COUNT(*) FROM instructors"),
            "vehicles": count("SELECT COUNT(*) FROM vehicles"),
            "lessons": count("SELECT COUNT(*) FROM lessons"),
            "completed": count("SELECT COUNT(*) FROM lessons WHERE status='Completed'"),
            "paid": paid,
            "pending": pending
        }
