
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "classroom.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()

    try:
        conn.executescript("""

        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            enrollment_no TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT,
            capture_method TEXT,
            UNIQUE(student_id, session_id),
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS lessons (
            lesson_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT,
            material_path TEXT,
            video_path TEXT
        );

        CREATE TABLE IF NOT EXISTS doubts (
            doubt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            question_text TEXT,
            answer_text TEXT,
            created_at TEXT,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS questions (
            question_id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER,
            question_text TEXT NOT NULL,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            correct_option TEXT,
            FOREIGN KEY(lesson_id)
                REFERENCES lessons(lesson_id)
        );

        CREATE TABLE IF NOT EXISTS exam_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            exam_id INTEGER,
            submitted_at TEXT,
            score REAL,
            percentage REAL,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
        );

        CREATE TABLE IF NOT EXISTS responses (
            response_id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER,
            question_id INTEGER,
            selected_option TEXT,
            is_correct INTEGER,
            FOREIGN KEY(attempt_id)
                REFERENCES exam_attempts(attempt_id),
            FOREIGN KEY(question_id)
                REFERENCES questions(question_id)
        );

        CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_attendance_student
        ON attendance(student_id);

        CREATE INDEX IF NOT EXISTS idx_attendance_session
        ON attendance(session_id);

        CREATE INDEX IF NOT EXISTS idx_exam_student
        ON exam_attempts(student_id);

        CREATE INDEX IF NOT EXISTS idx_doubts_student
        ON doubts(student_id);

        CREATE INDEX IF NOT EXISTS idx_responses_attempt
        ON responses(attempt_id);

        """)

    finally:
        conn.close()


def get_students():
    conn = get_connection()

    try:
        students = conn.execute(
            "SELECT * FROM students ORDER BY student_id"
        ).fetchall()

        return [dict(student) for student in students]

    finally:
        conn.close()
