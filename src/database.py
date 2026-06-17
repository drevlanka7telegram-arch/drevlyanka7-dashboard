import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "applicants.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS applicants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            middle_name TEXT,
            birth_date TEXT,
            passport TEXT,
            snils TEXT,
            address TEXT,
            phone TEXT,
            email TEXT,
            faculty TEXT,
            direction TEXT,
            ege_scores TEXT,
            consent BOOLEAN DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_applicant(data: dict) -> int:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO applicants (
            last_name, first_name, middle_name, birth_date, passport,
            snils, address, phone, email, faculty, direction, ege_scores, consent
        ) VALUES (:last_name, :first_name, :middle_name, :birth_date, :passport,
                  :snils, :address, :phone, :email, :faculty, :direction, :ege_scores, :consent)
    ''', data)
    applicant_id = cur.lastrowid
    conn.commit()
    conn.close()
    return applicant_id

def get_all_applicants() -> list:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT id, last_name, first_name, faculty, direction, created_at FROM applicants ORDER BY created_at DESC')
    rows = cur.fetchall()
    conn.close()
    return rows

def get_applicant(applicant_id: int) -> dict:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT * FROM applicants WHERE id = ?', (applicant_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        columns = [desc[0] for desc in cur.description]
        return dict(zip(columns, row))
    return None

if __name__ == "__main__":
    init_db()
    print("Database initialized")