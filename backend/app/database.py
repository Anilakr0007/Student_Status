from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

DATABASE_PATH = Path(__file__).resolve().parents[1] / "student_status.db"


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    with connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                student_code TEXT NOT NULL UNIQUE,
                initials TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                city TEXT NOT NULL,
                emergency_contact_name TEXT NOT NULL,
                emergency_contact_phone TEXT NOT NULL,
                course TEXT NOT NULL,
                batch TEXT NOT NULL,
                enrollment_date TEXT NOT NULL,
                fee_plan TEXT NOT NULL,
                total_fee INTEGER NOT NULL CHECK (total_fee >= 0),
                paid_amount INTEGER NOT NULL CHECK (paid_amount >= 0),
                status TEXT NOT NULL CHECK (status IN ('Paid', 'Due soon', 'Overdue')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS payments (
                id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL REFERENCES students(id),
                amount INTEGER NOT NULL CHECK (amount > 0),
                method TEXT NOT NULL CHECK (method IN ('upi', 'card', 'bank_transfer', 'cash')),
                reference TEXT,
                paid_on TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL REFERENCES students(id),
                document_type TEXT NOT NULL,
                file_name TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('missing', 'under_review', 'approved', 'rejected', 'expired')),
                rejection_reason TEXT,
                expires_on TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS attendance (
                id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL REFERENCES students(id),
                session_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('present', 'absent', 'late', 'excused')),
                UNIQUE(student_id, session_date)
            );
            CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);
            CREATE INDEX IF NOT EXISTS idx_payments_student ON payments(student_id);
            CREATE INDEX IF NOT EXISTS idx_documents_student ON documents(student_id);
            """
        )
        if connection.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            seed_students(connection)
        elif connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0] == 0:
            for student in connection.execute("SELECT id, student_code FROM students"):
                connection.executemany(
                    "INSERT INTO documents (id, student_id, document_type, file_name, status, expires_on) VALUES (?, ?, ?, ?, ?, ?)",
                    [
                        (str(uuid4()), student["id"], "Identity proof", f"{student['student_code']}-identity.pdf", "approved", "2028-01-12"),
                        (str(uuid4()), student["id"], "Enrollment agreement", f"{student['student_code']}-agreement.pdf", "approved", None),
                    ],
                )


def seed_students(connection: sqlite3.Connection) -> None:
    rows = [
        ("STU-1001", "JM", "Jordan Mitchell", "jordan.mitchell@email.com", "+91-9876543210", "1998-05-12", "Bengaluru", "Maya Mitchell", "+91-9876501234", "Product Design", "PD-04 · Spring 2025", "2025-01-12", "Full payment", 85000, 85000, "Paid"),
        ("STU-1002", "SK", "Sana Khan", "sana.khan@email.com", "+91-9876543211", "2000-08-21", "Hyderabad", "Aamir Khan", "+91-9876501235", "Full-stack Engineering", "FE-12 · Spring 2025", "2025-01-18", "Monthly · 6 instalments", 120000, 80000, "Due soon"),
        ("STU-1003", "OL", "Owen Lee", "owen.lee@email.com", "+91-9876543212", "1997-02-04", "Chennai", "Anita Lee", "+91-9876501236", "Data Analytics", "DA-08 · Winter 2025", "2024-11-04", "Full payment", 95000, 95000, "Paid"),
        ("STU-1004", "NA", "Nia Adams", "nia.adams@email.com", "+91-9876543213", "1999-11-19", "Pune", "Chris Adams", "+91-9876501237", "Product Design", "PD-04 · Spring 2025", "2025-01-12", "Monthly · 6 instalments", 85000, 65000, "Overdue"),
        ("STU-1005", "RP", "Ravi Patel", "ravi.patel@email.com", "+91-9876543214", "1998-09-30", "Mumbai", "Kiran Patel", "+91-9876501238", "Full-stack Engineering", "FE-11 · Winter 2025", "2024-11-10", "Full payment", 120000, 120000, "Paid"),
    ]
    for row in rows:
        student_id = str(uuid4())
        connection.execute(
            """INSERT INTO students
            (id, student_code, initials, name, email, phone, date_of_birth, city,
             emergency_contact_name, emergency_contact_phone, course, batch,
             enrollment_date, fee_plan, total_fee, paid_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (student_id, *row),
        )
        if row[14] > 0:
            connection.execute(
                "INSERT INTO payments (id, student_id, amount, method, reference, paid_on) VALUES (?, ?, ?, ?, ?, ?)",
                (str(uuid4()), student_id, row[14], "upi", f"SEED-{row[0]}", row[12]),
            )
        connection.executemany(
            "INSERT INTO documents (id, student_id, document_type, file_name, status, expires_on) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (str(uuid4()), student_id, "Identity proof", f"{row[0]}-identity.pdf", "approved", "2028-01-12"),
                (str(uuid4()), student_id, "Enrollment agreement", f"{row[0]}-agreement.pdf", "approved", None),
            ],
        )
        connection.execute(
            "INSERT INTO attendance (id, student_id, session_date, status) VALUES (?, ?, ?, ?)",
            (str(uuid4()), student_id, "2026-08-27", "present"),
        )


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    result = dict(row)
    result["id"] = UUID(result["id"])
    result["balance"] = result["total_fee"] - result["paid_amount"]
    return result
