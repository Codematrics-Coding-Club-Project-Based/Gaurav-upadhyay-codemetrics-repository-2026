"""
Database module - Handles all SQLite operations for Student Management System
"""
import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(__file__), "students.db")


def get_connection():
    """Returns a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Creates all required tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT UNIQUE NOT NULL,
            first_name  TEXT NOT NULL,
            last_name   TEXT NOT NULL,
            email       TEXT,
            phone       TEXT,
            gender      TEXT,
            dob         TEXT,
            address     TEXT,
            department  TEXT,
            course      TEXT,
            year        INTEGER,
            enrollment_date TEXT,
            status      TEXT DEFAULT 'Active',
            photo_path  TEXT,
            created_at  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS grades (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT NOT NULL,
            subject     TEXT NOT NULL,
            marks       REAL NOT NULL,
            max_marks   REAL NOT NULL DEFAULT 100,
            grade       TEXT,
            semester    TEXT,
            exam_date   TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT NOT NULL,
            date        TEXT NOT NULL,
            status      TEXT NOT NULL CHECK(status IN ('Present','Absent','Late')),
            subject     TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS fees (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT NOT NULL,
            amount      REAL NOT NULL,
            paid_date   TEXT NOT NULL,
            due_date    TEXT,
            fee_type    TEXT,
            status      TEXT DEFAULT 'Paid',
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        );
    """)

    conn.commit()
    conn.close()


# ─────────────────────────── STUDENT CRUD ───────────────────────────

def add_student(data: dict) -> bool:
    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO students
              (student_id, first_name, last_name, email, phone, gender,
               dob, address, department, course, year, enrollment_date, status)
            VALUES
              (:student_id, :first_name, :last_name, :email, :phone, :gender,
               :dob, :address, :department, :course, :year, :enrollment_date, :status)
        """, data)
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def update_student(data: dict) -> bool:
    try:
        conn = get_connection()
        conn.execute("""
            UPDATE students SET
              first_name=:first_name, last_name=:last_name, email=:email,
              phone=:phone, gender=:gender, dob=:dob, address=:address,
              department=:department, course=:course, year=:year,
              enrollment_date=:enrollment_date, status=:status
            WHERE student_id=:student_id
        """, data)
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def delete_student(student_id: str) -> bool:
    try:
        conn = get_connection()
        conn.execute("DELETE FROM students WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM grades WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM fees WHERE student_id=?", (student_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def get_all_students(search="", department="All", status="All"):
    conn = get_connection()
    query = "SELECT * FROM students WHERE 1=1"
    params = []

    if search:
        query += """ AND (first_name LIKE ? OR last_name LIKE ?
                          OR student_id LIKE ? OR email LIKE ?)"""
        like = f"%{search}%"
        params += [like, like, like, like]

    if department != "All":
        query += " AND department=?"
        params.append(department)

    if status != "All":
        query += " AND status=?"
        params.append(status)

    query += " ORDER BY first_name, last_name"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_student(student_id: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM students WHERE student_id=?", (student_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_departments():
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT department FROM students WHERE department IS NOT NULL"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows if r[0]]


# ──────────────────────────── GRADES ────────────────────────────────

def add_grade(data: dict):
    conn = get_connection()
    # Auto-compute letter grade
    pct = (data["marks"] / data["max_marks"]) * 100
    if pct >= 90:
        grade = "A+"
    elif pct >= 80:
        grade = "A"
    elif pct >= 70:
        grade = "B+"
    elif pct >= 60:
        grade = "B"
    elif pct >= 50:
        grade = "C"
    elif pct >= 40:
        grade = "D"
    else:
        grade = "F"
    data["grade"] = grade
    conn.execute("""
        INSERT INTO grades (student_id, subject, marks, max_marks, grade, semester, exam_date)
        VALUES (:student_id, :subject, :marks, :max_marks, :grade, :semester, :exam_date)
    """, data)
    conn.commit()
    conn.close()


def get_grades(student_id: str):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM grades WHERE student_id=? ORDER BY semester, subject",
        (student_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_grade(grade_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM grades WHERE id=?", (grade_id,))
    conn.commit()
    conn.close()


# ─────────────────────────── ATTENDANCE ─────────────────────────────

def add_attendance(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO attendance (student_id, date, status, subject)
        VALUES (:student_id, :date, :status, :subject)
    """, data)
    conn.commit()
    conn.close()


def get_attendance(student_id: str):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM attendance WHERE student_id=? ORDER BY date DESC",
        (student_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_attendance_summary(student_id: str):
    conn = get_connection()
    total = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE student_id=?", (student_id,)
    ).fetchone()[0]
    present = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE student_id=? AND status='Present'",
        (student_id,)
    ).fetchone()[0]
    conn.close()
    return total, present


# ─────────────────────────────── FEES ───────────────────────────────

def add_fee(data: dict):
    conn = get_connection()
    conn.execute("""
        INSERT INTO fees (student_id, amount, paid_date, due_date, fee_type, status)
        VALUES (:student_id, :amount, :paid_date, :due_date, :fee_type, :status)
    """, data)
    conn.commit()
    conn.close()


def get_fees(student_id: str):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM fees WHERE student_id=? ORDER BY paid_date DESC",
        (student_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_fee(fee_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM fees WHERE id=?", (fee_id,))
    conn.commit()
    conn.close()


# ──────────────────────────── STATS ─────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    total    = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    active   = conn.execute("SELECT COUNT(*) FROM students WHERE status='Active'").fetchone()[0]
    inactive = conn.execute("SELECT COUNT(*) FROM students WHERE status='Inactive'").fetchone()[0]
    depts    = conn.execute("SELECT COUNT(DISTINCT department) FROM students").fetchone()[0]
    avg_att  = 0

    rows = conn.execute("SELECT student_id FROM students").fetchall()
    att_list = []
    for r in rows:
        tot, pres = 0, 0
        tot  = conn.execute("SELECT COUNT(*) FROM attendance WHERE student_id=?",  (r[0],)).fetchone()[0]
        pres = conn.execute("SELECT COUNT(*) FROM attendance WHERE student_id=? AND status='Present'", (r[0],)).fetchone()[0]
        if tot > 0:
            att_list.append(pres / tot * 100)
    avg_att = round(sum(att_list) / len(att_list), 1) if att_list else 0

    dept_dist = conn.execute("""
        SELECT department, COUNT(*) as cnt FROM students
        WHERE department IS NOT NULL GROUP BY department ORDER BY cnt DESC
    """).fetchall()

    conn.close()
    return {
        "total": total,
        "active": active,
        "inactive": inactive,
        "departments": depts,
        "avg_attendance": avg_att,
        "dept_distribution": [(r[0], r[1]) for r in dept_dist],
    }
