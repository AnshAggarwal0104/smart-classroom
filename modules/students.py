
import streamlit as st
import pandas as pd

from database.db import get_connection, get_students


def register_student(student_id, name, enrollment_no):

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO students (student_id, name, enrollment_no)
            VALUES (?, ?, ?)
            """,
            (student_id, name, enrollment_no)
        )

        conn.commit()
        return True, "Student registered successfully!"

    except Exception as e:
        return False, f"Registration failed: {e}"

    finally:
        conn.close()


def generate_sample_students():

    conn = get_connection()

    added = 0

    for i in range(1, 25):

        student_id = f"STU{i:03d}"
        name = f"Student {i:02d}"
        enrollment_no = f"ENR2026{i:03d}"

        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO students
            (student_id, name, enrollment_no)
            VALUES (?, ?, ?)
            """,
            (student_id, name, enrollment_no)
        )

        added += cursor.rowcount

    conn.commit()
    conn.close()

    return added


def render_students_page():

    st.title("👨‍🎓 Student Management")

    st.write("Register students and manage classroom records.")

    tab1, tab2, tab3 = st.tabs([
        "Add Student",
        "Import CSV",
        "View Students"
    ])

    # TAB 1: MANUAL REGISTRATION

    with tab1:

        st.subheader("Register New Student")

        with st.form("student_form"):

            student_id = st.text_input(
                "Student ID",
                placeholder="STU025"
            )

            name = st.text_input(
                "Student Name",
                placeholder="Enter student name"
            )

            enrollment_no = st.text_input(
                "Enrollment Number",
                placeholder="ENR2026025"
            )

            submitted = st.form_submit_button(
                "Register Student"
            )

            if submitted:

                if not student_id.strip() or not name.strip() or not enrollment_no.strip():
                    st.error("Please fill all fields.")

                else:

                    success, message = register_student(
                        student_id.strip(),
                        name.strip(),
                        enrollment_no.strip()
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    # TAB 2: CSV IMPORT

    with tab2:

        st.subheader("Import Students from CSV")

        sample_csv = pd.DataFrame({
            "student_id": ["STU025", "STU026"],
            "name": ["Student 25", "Student 26"],
            "enrollment_no": ["ENR2026025", "ENR2026026"]
        })

        st.download_button(
            "Download CSV Template",
            sample_csv.to_csv(index=False),
            "students_template.csv",
            "text/csv"
        )

        uploaded_file = st.file_uploader(
            "Upload Student CSV",
            type=["csv"]
        )

        if uploaded_file is not None:

            if st.button("Import Students"):

                df = pd.read_csv(uploaded_file, dtype=str)

                required = [
                    "student_id",
                    "name",
                    "enrollment_no"
                ]

                if not all(col in df.columns for col in required):

                    st.error("CSV must contain student_id, name and enrollment_no.")

                else:

                    added = 0
                    skipped = 0

                    for _, row in df.iterrows():

                        values = [
                            row[col].strip()
                            if pd.notna(row[col]) else ""
                            for col in required
                        ]

                        if not all(values):
                            skipped += 1
                            continue

                        success, _ = register_student(
                            values[0],
                            values[1],
                            values[2]
                        )

                        if success:
                            added += 1
                        else:
                            skipped += 1

                    st.success(f"{added} students imported successfully.")

                    if skipped:
                        st.warning(f"{skipped} records skipped (duplicates or invalid data).")

                    st.rerun()

    # TAB 3: VIEW STUDENTS

    with tab3:

        st.subheader("Registered Students")

        students = get_students()

        if students:

            df = pd.DataFrame(students)

            st.metric("Total Registered Students", len(df))

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Export Student Records",
                df.to_csv(index=False),
                "student_records.csv",
                "text/csv"
            )

        else:

            st.info("No students registered yet.")

    st.divider()

    st.subheader("Quick Setup")

    if st.button("Generate 24 Sample Students"):

        added = generate_sample_students()

        st.success(
            f"{added} sample student profiles created."
        )

        st.rerun()
