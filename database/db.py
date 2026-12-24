import sqlite3
import uuid

from pathlib import Path
from datetime import datetime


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

        CREATE TABLE IF NOT EXISTS attendance_sessions (
            session_id TEXT PRIMARY KEY,
            class_id TEXT,
            subject TEXT NOT NULL,
            session_date TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            status TEXT DEFAULT 'Active'
                CHECK(status IN ('Active', 'Completed'))
        );

        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT DEFAULT 'Present',
            capture_method TEXT,
            UNIQUE(student_id, session_id),
            FOREIGN KEY(student_id)
                REFERENCES students(student_id),
            FOREIGN KEY(session_id)
                REFERENCES attendance_sessions(session_id)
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

        CREATE INDEX IF NOT EXISTS idx_session_date
        ON attendance_sessions(session_date);

        """)

    finally:
        conn.close()


# --------------------------------
# STUDENT FUNCTIONS
# --------------------------------


def get_students():

    conn = get_connection()

    try:
        students = conn.execute(
            "SELECT * FROM students ORDER BY student_id"
        ).fetchall()

        return [dict(s) for s in students]

    finally:
        conn.close()


# --------------------------------
# ATTENDANCE SESSION FUNCTIONS
# --------------------------------


def create_attendance_session(
    subject,
    class_id="Class 1"
):

    conn = get_connection()

    try:

        session_id = str(uuid.uuid4())

        now = datetime.now()

        conn.execute("""
            INSERT INTO attendance_sessions
            (
                session_id,
                class_id,
                subject,
                session_date,
                started_at,
                status
            )
            VALUES (?, ?, ?, ?, ?, 'Active')
        """, (
            session_id,
            class_id,
            subject,
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S")
        ))

        conn.commit()

        return session_id

    finally:
        conn.close()


def get_active_sessions():

    conn = get_connection()

    try:

        sessions = conn.execute("""
            SELECT *
            FROM attendance_sessions
            WHERE status = 'Active'
            ORDER BY session_date DESC, started_at DESC
        """).fetchall()

        return [dict(s) for s in sessions]

    finally:
        conn.close()


def close_attendance_session(session_id):

    conn = get_connection()

    try:

        cursor = conn.execute("""
            UPDATE attendance_sessions
            SET status = 'Completed',
                ended_at = ?
            WHERE session_id = ?
            AND status = 'Active'
        """, (
            datetime.now().strftime("%H:%M:%S"),
            session_id
        ))

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()


# --------------------------------
# RECORD ATTENDANCE
# --------------------------------


def mark_attendance(
    student_id,
    session_id,
    capture_method="manual",
    status="Present"
):

    conn = get_connection()

    try:
        # Check student
        student = conn.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = ?
        """, (student_id,)).fetchone()

        if not student:
            return False, f"Student ID {student_id} does not exist."

        # Check session
        session = conn.execute("""
            SELECT session_id, status
            FROM attendance_sessions
            WHERE session_id = ?
        """, (session_id,)).fetchone()

        if not session:
            return False, "Attendance session does not exist."

        if session["status"] != "Active":
            return False, "Attendance session is not active."

        if status not in ("Present", "Absent", "Late"):
            return False, "Invalid attendance status."

        now = datetime.now()

        cursor = conn.execute("""
            INSERT INTO attendance (
                student_id,
                session_id,
                date,
                time,
                status,
                capture_method
            )
            VALUES (?, ?, ?, ?, ?, ?)

            ON CONFLICT(student_id, session_id)
            DO NOTHING
        """, (
            student_id,
            session_id,
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            status,
            capture_method
        ))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Attendance already recorded."

        return True, "Attendance recorded successfully."

    except sqlite3.IntegrityError as e:
        conn.rollback()
        return False, f"Database integrity error: {e}"

    finally:
        conn.close()



# --------------------------------
# GET ATTENDANCE RECORDS
# --------------------------------


def get_session_attendance(session_id):

    conn = get_connection()

    try:

        records = conn.execute("""
            SELECT
                a.attendance_id,
                a.student_id,
                s.name,
                s.enrollment_no,
                a.date,
                a.time,
                a.status,
                a.capture_method

            FROM attendance a

            JOIN students s
            ON a.student_id = s.student_id

            WHERE a.session_id = ?

            ORDER BY s.name
        """, (session_id,)).fetchall()

        return [dict(r) for r in records]

    finally:
        conn.close()


def get_attendance_summary(session_id):

    conn = get_connection()

    try:

        result = conn.execute("""
            SELECT
                COUNT(*) AS total_marked,

                SUM(
                    CASE WHEN status = 'Present'
                    THEN 1 ELSE 0 END
                ) AS present,

                SUM(
                    CASE WHEN status = 'Absent'
                    THEN 1 ELSE 0 END
                ) AS absent,

                SUM(
                    CASE WHEN status = 'Late'
                    THEN 1 ELSE 0 END
                ) AS late

            FROM attendance

            WHERE session_id = ?
        """, (session_id,)).fetchone()

        return dict(result)

    finally:
        conn.close()


def get_completed_sessions():

    conn = get_connection()

    try:

        sessions = conn.execute("""
            SELECT
                session_id,
                class_id,
                subject,
                session_date,
                started_at,
                ended_at,
                status

            FROM attendance_sessions

            WHERE status = 'Completed'

            ORDER BY session_date DESC, started_at DESC
        """).fetchall()

        return [dict(s) for s in sessions]

    finally:
        conn.close()