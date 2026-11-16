
import streamlit as st
import pandas as pd
from datetime import datetime
from database.db import get_connection, get_students


SAMPLE_QUESTIONS = [
    (
        "What is the full form of CPU?",
        "Central Processing Unit",
        "Centre Processing Unit",
        "Central Process Unit",
        "Central Process Unit",
        "A"
    ),
    (
        "RAM stands for ",
        "Read Access Memory",
        "Random Access Memory",
        "Readily Available Memory",
        "Random Available Memory",
        "B"
    ),
    (
        "What is the full form of ML?",
        "Machine Learning",
        "Maximum Logic",
        "Manual Language",
        "Machine Logic",
        "A"
    ),
    (
        "Which of the folowing is Not a programming langugage?",
        "Microsoft Word",
        "Python",
        "Java",
        "HTML",
        "A"
    ),
    (
        "WHich part of the computer is responsible for executing instructions?",
        "Hard Disk",
        "CPU",
        "RAM",
        "Motherboard",
        "B"
    ),
    (
        "What is the full form of GUI?",
        "Graphical User Interface",
        "General User Interface",
        "Guided User Interface",
        "Graphical User Interaction",
        "A"
    ),
    (
        "What type of Software is used to surf the web?",
        "Operating System",
        "Web Browser",
        "Database",
        "Text Editor",
        "B"
    ),
    (
        "What does HTTP stand for?",
        "Hyper Text Transmission Protocol",
        "Hyper Text Transfer Protocol",
        "Hyper Transfer Text Protocol",
        "Hyper Transmission Text Protocol",
        "B"
    ),
    (
        "What is the smallest unit of data in a computer?",
        "Megabyte",
        "Byte",
        "Bit",
        "Nibble",
        "C"
    ),
    (
        "What is the purpose of the ALU in a Computer?",
        "To perform arithmetic and logic operations",
        "To manage memory",
        "To manage storage",
        "To control input and output",
        "A"
    )
]


def initialize_exam_questions():
    conn = get_connection()

    count = conn.execute(
        "SELECT COUNT(*) FROM questions"
    ).fetchone()[0]

    if count == 0:
        for question in SAMPLE_QUESTIONS:
            conn.execute(
                """
                INSERT INTO questions
                (question_text, option_a, option_b,
                 option_c, option_d, correct_option)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                question
            )

        conn.commit()

    conn.close()


def get_exam_questions():
    conn = get_connection()

    rows = conn.execute(
        """
        SELECT * FROM questions
        ORDER BY question_id
        """
    ).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def submit_exam(student_id, questions, answers):
    total = len(questions)
    score = 0

    for question in questions:
        selected = answers.get(question["question_id"])

        if selected == question["correct_option"]:
            score += 1

    percentage = (score / total) * 100 if total else 0

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            INSERT INTO exam_attempts
            (student_id, exam_id, submitted_at, score, percentage)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                student_id,
                1,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                score,
                percentage
            )
        )

        attempt_id = cursor.lastrowid

        for question in questions:
            selected = answers.get(question["question_id"])

            is_correct = int(
                selected == question["correct_option"]
            )

            conn.execute(
                """
                INSERT INTO responses
                (attempt_id, question_id, selected_option, is_correct)
                VALUES (?, ?, ?, ?)
                """,
                (
                    attempt_id,
                    question["question_id"],
                    selected,
                    is_correct
                )
            )

        conn.commit()
        return True, score, percentage

    except Exception as e:
        conn.rollback()
        return False, str(e), 0

    finally:
        conn.close()


def render_exam_page():
    st.title("📝 MCQ Examination System")
    st.write("Attempt the examination and get your result automatically.")

    students = get_students()

    if not students:
        st.warning("Please register students first.")
        return

    initialize_exam_questions()
    questions = get_exam_questions()

    if not questions:
        st.warning("No examination questions are available.")
        return

    student_options = {
        f"{s['student_id']} - {s['name']}": s["student_id"]
        for s in students
    }

    selected_student = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    st.info(
        f"Total Questions: {len(questions)} | "
        f"Total Marks: {len(questions)}"
    )

    with st.form("mcq_exam_form"):
        answers = {}

        for index, question in enumerate(questions, start=1):
            st.subheader(f"Question {index}")
            st.write(question["question_text"])

            options = [
                ("A", question["option_a"]),
                ("B", question["option_b"]),
                ("C", question["option_c"]),
                ("D", question["option_d"])
            ]

            selected = st.radio(
                "Choose your answer",
                options,
                format_func=lambda option: (
                    f"{option[0]}. {option[1]}"
                ),
                key=f"question_{question['question_id']}"
            )

            answers[question["question_id"]] = selected[0]
            st.divider()

        submitted = st.form_submit_button(
            "Submit Examination",
            type="primary"
        )

    if submitted:
        success, result, percentage = submit_exam(
            student_options[selected_student],
            questions,
            answers
        )

        if success:
            st.success("Examination submitted successfully!")

            st.subheader("Your Examination Result")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Score", f"{result}/{len(questions)}")

            with col2:
                st.metric("Percentage", f"{percentage:.2f}%")

            with col3:
                st.metric(
                    "Incorrect Answers",
                    len(questions) - result
                )

            if percentage >= 80:
                st.success("Excellent performance!")
            elif percentage >= 50:
                st.info("Good effort! Keep practising.")
            else:
                st.warning("Keep learning and try again.")

        else:
            st.error(f"Could not save examination: {result}")

    st.divider()
    st.subheader("Examination History")

    conn = get_connection()

    history = conn.execute(
        """
        SELECT students.name,
               exam_attempts.submitted_at,
               exam_attempts.score,
               exam_attempts.percentage
        FROM exam_attempts
        JOIN students
        ON exam_attempts.student_id = students.student_id
        ORDER BY exam_attempts.attempt_id DESC
        """
    ).fetchall()

    conn.close()

    if history:
        df = pd.DataFrame([dict(row) for row in history])
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "Download Exam Results CSV",
            df.to_csv(index=False),
            "exam_results.csv",
            "text/csv"
        )
    else:
        st.info("No examination attempts recorded yet.")
