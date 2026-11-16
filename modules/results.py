
import streamlit as st
import pandas as pd

from database.db import get_connection


def get_analytics_data():
    conn = get_connection()

    students = pd.read_sql_query(
        "SELECT student_id, name, enrollment_no FROM students",
        conn
    )

    attendance = pd.read_sql_query(
        """
        SELECT student_id, session_id, date, status
        FROM attendance
        """,
        conn
    )

    exams = pd.read_sql_query(
        """
        SELECT student_id, score, percentage, submitted_at
        FROM exam_attempts
        """,
        conn
    )

    conn.close()

    return students, attendance, exams


def render_results_page():
    st.title("📊 Results & Analytics Dashboard")
    st.write(
        "View student attendance, examination performance "
        "and overall classroom statistics."
    )

    students, attendance, exams = get_analytics_data()

    if students.empty:
        st.warning("No students registered yet.")
        return

    total_students = len(students)

    total_sessions = (
        attendance["session_id"].nunique()
        if not attendance.empty else 0
    )

    total_attendance = len(attendance)

    average_score = (
        exams["percentage"].mean()
        if not exams.empty else 0
    )

    # Main statistics
    st.subheader("Classroom Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Total Class Sessions", total_sessions)
    col3.metric("Attendance Records", total_attendance)
    col4.metric("Average Exam Score", f"{average_score:.1f}%")

    st.divider()

    # Attendance analytics
    st.subheader("📅 Attendance Analytics")

    if not attendance.empty:
        attendance_summary = (
            attendance.groupby("student_id")
            .size()
            .reset_index(name="Classes Attended")
        )

        attendance_summary = students.merge(
            attendance_summary,
            on="student_id",
            how="left"
        )

        attendance_summary["Classes Attended"] = (
            attendance_summary["Classes Attended"]
            .fillna(0)
        )

        if total_sessions > 0:
            attendance_summary["Attendance Percentage"] = (
                attendance_summary["Classes Attended"]
                / total_sessions * 100
            )
        else:
            attendance_summary["Attendance Percentage"] = 0

        st.bar_chart(
            attendance_summary.set_index("name")[
                "Attendance Percentage"
            ]
        )

        st.dataframe(
            attendance_summary[
                [
                    "student_id",
                    "name",
                    "Classes Attended",
                    "Attendance Percentage"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No attendance records available yet.")

    st.divider()

    # Examination analytics
    st.subheader("📝 Examination Performance")

    if not exams.empty:
        exam_summary = (
            exams.groupby("student_id")
            .agg(
                Total_Attempts=("score", "count"),
                Average_Score=("percentage", "mean"),
                Highest_Score=("percentage", "max")
            )
            .reset_index()
        )

        exam_summary = students.merge(
            exam_summary,
            on="student_id",
            how="left"
        )

        exam_summary[
            ["Total_Attempts", "Average_Score", "Highest_Score"]
        ] = exam_summary[
            ["Total_Attempts", "Average_Score", "Highest_Score"]
        ].fillna(0)

        st.bar_chart(
            exam_summary.set_index("name")["Average_Score"]
        )

        st.dataframe(
            exam_summary[
                [
                    "student_id",
                    "name",
                    "Total_Attempts",
                    "Average_Score",
                    "Highest_Score"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )

        # Top performers
        st.subheader("🏆 Top Performing Students")

        leaderboard = exam_summary.sort_values(
            by="Average_Score",
            ascending=False
        ).head(5)

        leaderboard = leaderboard[
            exam_summary["Total_Attempts"] > 0
        ]

        if not leaderboard.empty:
            st.dataframe(
                leaderboard[
                    ["name", "Total_Attempts", "Average_Score"]
                ].round(2),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No examination attempts available.")

    else:
        st.info("No examination results available yet.")

    st.divider()

    # Export reports
    st.subheader("📥 Download Reports")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "Download Student List",
            students.to_csv(index=False),
            "student_report.csv",
            "text/csv"
        )

    with col2:
        st.download_button(
            "Download Attendance",
            attendance.to_csv(index=False),
            "attendance_report.csv",
            "text/csv"
        )

    if not exams.empty:
        st.download_button(
            "Download Examination Results",
            exams.to_csv(index=False),
            "examination_report.csv",
            "text/csv"
        )
