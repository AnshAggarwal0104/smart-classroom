import streamlit as st

from database.db import create_tables, get_connection, get_students
from modules.students import render_students_page
from modules.attendance import render_attendance_page
from modules.face_registration import render_face_registration_page
from modules.classroom import render_classroom_page
from modules.doubt_solver import render_doubt_solver_page
from modules.examination import render_exam_page
from modules.results import render_results_page



# Page configuration
st.set_page_config(
    page_title="AI Smart Classroom",
    page_icon="🎓",
    layout="wide"
)



# Initialize database
create_tables()



# Get live dashboard statistics
def get_dashboard_stats():
    conn = get_connection()

    try:
        attendance = conn.execute(
            "SELECT COUNT(*) FROM attendance"
        ).fetchone()[0]

        lessons = conn.execute(
            "SELECT COUNT(*) FROM lessons"
        ).fetchone()[0]

        exams = conn.execute(
            "SELECT COUNT(*) FROM exam_attempts"
        ).fetchone()[0]

        average_score = conn.execute(
            "SELECT AVG(percentage) FROM exam_attempts"
        ).fetchone()[0]

        return attendance, lessons, exams, average_score or 0

    finally:
        conn.close()



# Sidebar navigation
st.sidebar.title("🎓 Smart Classroom")
st.sidebar.caption("AI-Based Classroom Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Student Management",
        "Face Registration",
        "Smart Attendance",
        "Digital Classroom",
        "AI Doubt Solver",
        "MCQ Examination",
        "Results & Analytics"
    ]
)



# Dashboard
if page == "Dashboard":

    st.title("🎓 AI-Based Smart Classroom")

    st.write(
        "Welcome to your intelligent classroom management platform. "
        "Manage students, attendance, learning materials, examinations "
        "and academic performance in one place."
    )

    students = get_students()
    attendance, lessons, exams, average_score = get_dashboard_stats()

    st.subheader("📊 Classroom Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Students",
        len(students)
    )

    col2.metric(
        "Attendance Records",
        attendance
    )

    col3.metric(
        "Lessons Uploaded",
        lessons
    )

    col4.metric(
        "Average Exam Score",
        f"{average_score:.1f}%"
    )

    st.divider()

    st.subheader("🚀 Application Modules")

    col1, col2 = st.columns(2)

    with col1:
        st.info("👨‍🎓 **Student Management**\n\nRegister, import and manage student records.")

        st.info("📷 **Smart Attendance**\n\nCapture classroom images and record verified attendance.")

        st.info("📚 **Digital Classroom**\n\nUpload and access learning materials.")

    with col2:
        st.info("🤖 **AI Doubt Solver**\n\nGenerate AI-powered explanations for student questions.")

        st.info("📝 **MCQ Examination**\n\nConduct quizzes and automatically calculate marks.")

        st.info("📊 **Results & Analytics**\n\nAnalyse attendance and examination performance.")

    st.divider()

    st.subheader("📝 Examination Activity")
    st.metric("Total Examination Attempts", exams)

    st.caption(
        "Dashboard statistics are retrieved directly from the SQLite database."
    )



# Student Management
elif page == "Student Management":
    render_students_page()



# Face Registration
elif page == "Face Registration":
    render_face_registration_page()



# Smart Attendance
elif page == "Smart Attendance":
    render_attendance_page()



# Digital Classroom
elif page == "Digital Classroom":
    render_classroom_page()



# AI Doubt Solver
elif page == "AI Doubt Solver":
    render_doubt_solver_page()



# MCQ Examination
elif page == "MCQ Examination":
    render_exam_page()



# Results & Analytics
elif page == "Results & Analytics":
    render_results_page()