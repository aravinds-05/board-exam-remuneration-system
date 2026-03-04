"""
Database module for Board Exam Remuneration Management System.
Handles SQLite connection and all CRUD operations.
"""

import sqlite3
import os
from datetime import datetime


DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "remuneration.db")


def get_connection():
    """Get a database connection, creating the DB directory if needed."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS examiners (
            examiner_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            phone TEXT,
            email TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            examiner_id INTEGER NOT NULL,
            scripts_evaluated INTEGER NOT NULL,
            evaluation_date TEXT NOT NULL,
            FOREIGN KEY (examiner_id) REFERENCES examiners(examiner_id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            examiner_id INTEGER NOT NULL,
            total_scripts INTEGER NOT NULL,
            rate_per_script REAL NOT NULL DEFAULT 15.0,
            total_payment REAL NOT NULL,
            payment_date TEXT NOT NULL,
            FOREIGN KEY (examiner_id) REFERENCES examiners(examiner_id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


# ─── Examiner CRUD ────────────────────────────────────────────────────────────

def add_examiner(name, subject, phone, email):
    conn = get_connection()
    conn.execute(
        "INSERT INTO examiners (name, subject, phone, email) VALUES (?, ?, ?, ?)",
        (name, subject, phone, email),
    )
    conn.commit()
    conn.close()


def get_all_examiners():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM examiners ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_examiner_by_id(examiner_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM examiners WHERE examiner_id = ?", (examiner_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_examiner(examiner_id, name, subject, phone, email):
    conn = get_connection()
    conn.execute(
        "UPDATE examiners SET name=?, subject=?, phone=?, email=? WHERE examiner_id=?",
        (name, subject, phone, email, examiner_id),
    )
    conn.commit()
    conn.close()


def delete_examiner(examiner_id):
    conn = get_connection()
    conn.execute("DELETE FROM examiners WHERE examiner_id = ?", (examiner_id,))
    conn.commit()
    conn.close()


def search_examiners(query):
    conn = get_connection()
    like = f"%{query}%"
    rows = conn.execute(
        "SELECT * FROM examiners WHERE name LIKE ? OR subject LIKE ? OR phone LIKE ? OR email LIKE ? ORDER BY name",
        (like, like, like, like),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Evaluation CRUD ──────────────────────────────────────────────────────────

def add_evaluation(examiner_id, scripts_evaluated, evaluation_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO evaluations (examiner_id, scripts_evaluated, evaluation_date) VALUES (?, ?, ?)",
        (examiner_id, scripts_evaluated, evaluation_date),
    )
    conn.commit()
    conn.close()


def get_all_evaluations():
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.evaluation_id, e.examiner_id, ex.name AS examiner_name, ex.subject,
               e.scripts_evaluated, e.evaluation_date
        FROM evaluations e
        JOIN examiners ex ON e.examiner_id = ex.examiner_id
        ORDER BY e.evaluation_date DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_evaluations(limit=5):
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.evaluation_id, ex.name AS examiner_name, ex.subject,
               e.scripts_evaluated, e.evaluation_date
        FROM evaluations e
        JOIN examiners ex ON e.examiner_id = ex.examiner_id
        ORDER BY e.evaluation_date DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Payment CRUD ─────────────────────────────────────────────────────────────

def add_payment(examiner_id, total_scripts, rate_per_script, total_payment, payment_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO payments (examiner_id, total_scripts, rate_per_script, total_payment, payment_date) VALUES (?, ?, ?, ?, ?)",
        (examiner_id, total_scripts, rate_per_script, total_payment, payment_date),
    )
    conn.commit()
    conn.close()


def get_all_payments():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.payment_id, p.examiner_id, ex.name AS examiner_name, ex.subject,
               p.total_scripts, p.rate_per_script, p.total_payment, p.payment_date
        FROM payments p
        JOIN examiners ex ON p.examiner_id = ex.examiner_id
        ORDER BY p.payment_date DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Dashboard Stats ──────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    total_examiners = conn.execute("SELECT COUNT(*) FROM examiners").fetchone()[0]
    total_scripts = conn.execute(
        "SELECT COALESCE(SUM(scripts_evaluated), 0) FROM evaluations"
    ).fetchone()[0]
    total_payments = conn.execute(
        "SELECT COALESCE(SUM(total_payment), 0) FROM payments"
    ).fetchone()[0]
    conn.close()
    return {
        "total_examiners": total_examiners,
        "total_scripts": total_scripts,
        "total_payments": total_payments,
    }


# ─── Report Queries ───────────────────────────────────────────────────────────

def get_report_data(examiner_filter=None, subject_filter=None, date_from=None, date_to=None):
    conn = get_connection()
    query = """
        SELECT ex.name AS examiner_name, ex.subject,
               COALESCE(SUM(e.scripts_evaluated), 0) AS total_scripts,
               COALESCE(SUM(p.total_payment), 0) AS total_payment
        FROM examiners ex
        LEFT JOIN evaluations e ON ex.examiner_id = e.examiner_id
        LEFT JOIN payments p ON ex.examiner_id = p.examiner_id
        WHERE 1=1
    """
    params = []

    if examiner_filter and examiner_filter != "All":
        query += " AND ex.name = ?"
        params.append(examiner_filter)

    if subject_filter and subject_filter != "All":
        query += " AND ex.subject = ?"
        params.append(subject_filter)

    if date_from:
        query += " AND (e.evaluation_date >= ? OR e.evaluation_date IS NULL)"
        params.append(date_from)

    if date_to:
        query += " AND (e.evaluation_date <= ? OR e.evaluation_date IS NULL)"
        params.append(date_to)

    query += " GROUP BY ex.examiner_id ORDER BY ex.name"

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_subjects():
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT subject FROM examiners ORDER BY subject"
    ).fetchall()
    conn.close()
    return [r["subject"] for r in rows]


def get_examiner_names():
    conn = get_connection()
    rows = conn.execute(
        "SELECT examiner_id, name FROM examiners ORDER BY name"
    ).fetchall()
    conn.close()
    return [(r["examiner_id"], r["name"]) for r in rows]
