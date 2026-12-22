
import streamlit as st
import pandas as pd
import base64
from pathlib import Path
from database.db import get_connection

MATERIAL_DIR = Path("data/lessons")
MATERIAL_DIR.mkdir(parents=True, exist_ok=True)

def save_lesson(title, subject, uploaded_file):
    file_path = MATERIAL_DIR / uploaded_file.name

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO lessons (title, subject, material_path)
        VALUES (?, ?, ?)
        """,
        (title, subject, str(file_path))
    )
    conn.commit()
    conn.close()


def get_lessons():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM lessons ORDER BY lesson_id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def display_study_material(file_path):
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        with open(file_path, "rb") as file:
            base64_pdf = base64.b64encode(file.read()).decode("utf-8")

        pdf_display = f"""
            <iframe
                src="data:application/pdf;base64,{base64_pdf}"
                width="100%"
                height="650"
                type="application/pdf"
                style="border: 1px solid #ddd; border-radius: 10px;">
            </iframe>
        """

        st.markdown(pdf_display, unsafe_allow_html=True)

    elif extension in [".mp4", ".avi"]:
        st.video(str(file_path))

    elif extension in [".ppt", ".pptx"]:
        st.warning(
            "PowerPoint preview requires conversion to PDF. "
            "Please download the presentation for now."
        )

    else:
        st.error("This file format is not supported for preview.")


def render_classroom_page():
    st.title("📚 Digital Classroom")
    st.write("Upload and access classroom learning materials.")

    tab1, tab2 = st.tabs(["Upload Lesson", "View Lessons"])

    with tab1:
        st.subheader("Upload New Learning Material")

        title = st.text_input("Lesson Title")
        subject = st.text_input("Subject")

        uploaded_file = st.file_uploader(
            "Upload PDF, PPT, PPTX or video",
            type=["pdf", "ppt", "pptx", "mp4", "avi"]
        )

        if st.button("Upload Lesson", type="primary"):
            if not title.strip() or not subject.strip():
                st.error("Please enter the lesson title and subject.")
            elif uploaded_file is None:
                st.error("Please select a file.")
            else:
                save_lesson(title.strip(), subject.strip(), uploaded_file)
                st.success("Lesson uploaded successfully!")
                st.rerun()

    with tab2:
    st.subheader("Available Lessons")

    lessons = get_lessons()

    if not lessons:
        st.info("No lessons uploaded yet.")

    else:
        for lesson in lessons:

            with st.expander(
                f"📚 {lesson['title']} — {lesson['subject']}",
                expanded=False
            ):

                file_path = Path(lesson["material_path"])

                if file_path.exists():

                    st.write(f"**Subject:** {lesson['subject']}")
                    st.write(f"**Material:** {file_path.name}")

                    st.divider()

                    # Open study material on the same page
                    st.subheader("📖 Study Material Viewer")

                    display_study_material(file_path)

                    st.divider()

                    # Download button
                    with open(file_path, "rb") as file:
                        st.download_button(
                            "⬇️ Download Learning Material",
                            data=file.read(),
                            file_name=file_path.name,
                            key=f"download_{lesson['lesson_id']}"
                        )

                else:
                    st.error("The lesson file could not be found.")