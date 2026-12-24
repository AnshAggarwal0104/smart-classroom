import streamlit as st
import pandas as pd
import cloudconvert
import hashlib
import os

from pathlib import Path
from database.db import get_connection
from streamlit_pdf_viewer import pdf_viewer


# ==========================================
# MATERIAL DIRECTORIES
# ==========================================

MATERIAL_DIR = Path("data/lessons")
CONVERTED_DIR = MATERIAL_DIR / "converted"

MATERIAL_DIR.mkdir(parents=True, exist_ok=True)
CONVERTED_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# SAVE LESSON
# ==========================================

def save_lesson(title, subject, uploaded_file):

    # Prevent directory traversal through filenames
    safe_filename = Path(uploaded_file.name).name

    # Generate unique filename to prevent overwriting
    unique_id = hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()[:12]

    file_path = MATERIAL_DIR / f"{unique_id}_{safe_filename}"

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    conn = get_connection()

    try:

        conn.execute(
            """
            INSERT INTO lessons (title, subject, material_path)
            VALUES (?, ?, ?)
            """,
            (title, subject, str(file_path))
        )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# GET LESSONS
# ==========================================

def get_lessons():

    conn = get_connection()

    try:

        rows = conn.execute(
            """
            SELECT * FROM lessons
            ORDER BY lesson_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


# ==========================================
# CONVERT PPT/PPTX TO PDF
# ==========================================

def convert_ppt_to_pdf(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("PowerPoint file not found.")

    if not st.secrets.get("CLOUDCONVERT_API_KEY"):
        raise ValueError("CloudConvert API key is missing.")

    api_key = st.secrets["CLOUDCONVERT_API_KEY"]

    cloudconvert.configure(api_key=api_key)

    # Create unique PDF filename
    file_hash = hashlib.sha256(
        file_path.read_bytes()
    ).hexdigest()[:12]

    pdf_path = CONVERTED_DIR / f"{file_path.stem}_{file_hash}.pdf"

    # Reuse existing PDF if available
    if pdf_path.exists():
        return pdf_path

    input_format = file_path.suffix.lower().replace(".", "")

    if input_format not in ["ppt", "pptx"]:
        raise ValueError("Unsupported PowerPoint format.")

    # Create conversion job
    job = cloudconvert.Job.create(payload={

        "tasks": {

            "import-file": {
                "operation": "import/upload"
            },

            "convert-file": {
                "operation": "convert",
                "input": "import-file",
                "input_format": input_format,
                "output_format": "pdf"
            },

            "export-file": {
                "operation": "export/url",
                "input": "convert-file"
            }

        }

    })

    # Find upload task
    upload_task = next(
        task for task in job["tasks"]
        if task["name"] == "import-file"
    )

    # Upload PowerPoint file
    cloudconvert.Task.upload(
        file_name=str(file_path),
        task=upload_task
    )

    # Wait for conversion to finish
    job = cloudconvert.Job.wait(
        id=job["id"]
    )

    # Find export task
    export_task = next(
        task for task in job["tasks"]
        if task["name"] == "export-file"
    )

    export_files = export_task.get("result", {}).get("files", [])

    if not export_files:
        raise RuntimeError("PDF conversion produced no output.")

    export_url = export_files[0]["url"]

    # Download converted PDF
    cloudconvert.download(
        filename=str(pdf_path),
        url=export_url
    )

    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError("Converted PDF could not be downloaded.")

    return pdf_path


# ==========================================
# DISPLAY PDF
# ==========================================

def display_pdf(file_path):

    try:

        with open(file_path, "rb") as file:
            pdf_bytes = file.read()

        st.subheader("📖 Study Material Viewer")

        pdf_viewer(
            input=pdf_bytes,
            width=900
        )

    except Exception as e:

        st.error(f"Unable to display PDF: {e}")


# ==========================================
# DISPLAY VIDEO
# ==========================================

def display_video(file_path):

    try:

        with open(file_path, "rb") as file:
            video_bytes = file.read()

        st.subheader("🎬 Video Lesson")

        st.video(video_bytes)

    except Exception as e:

        st.error(f"Unable to play video: {e}")


# ==========================================
# DISPLAY STUDY MATERIAL
# ==========================================

def display_study_material(file_path):

    file_path = Path(file_path)

    if not file_path.exists():

        st.error("The lesson file could not be found.")
        return

    extension = file_path.suffix.lower()

    # PDF FILE
    if extension == ".pdf":

        display_pdf(file_path)

    # POWERPOINT FILE
    elif extension in [".ppt", ".pptx"]:

        st.subheader("📊 PowerPoint Presentation")

        try:

            with st.spinner(
                "Converting PowerPoint into PDF..."
            ):

                converted_pdf = convert_ppt_to_pdf(file_path)

            st.success(
                "PowerPoint converted successfully!"
            )

            display_pdf(converted_pdf)

        except Exception as e:

            st.error(
                f"PowerPoint conversion failed: {e}"
            )

    # VIDEO FILE
    elif extension in [".mp4", ".avi"]:

        display_video(file_path)

    else:

        st.error("Unsupported file format.")


# ==========================================
# DIGITAL CLASSROOM PAGE
# ==========================================

def render_classroom_page():

    st.title("📚 Digital Classroom")

    st.write(
        "Upload, view and download classroom learning materials."
    )

    tab1, tab2 = st.tabs(
        [
            "📤 Upload Lesson",
            "📖 View Lessons"
        ]
    )

    # ======================================
    # TAB 1: UPLOAD LESSON
    # ======================================

    with tab1:

        st.subheader("Upload New Learning Material")

        title = st.text_input(
            "Lesson Title",
            placeholder="Enter lesson title"
        )

        subject = st.text_input(
            "Subject",
            placeholder="Enter subject name"
        )

        uploaded_file = st.file_uploader(
            "Upload Learning Material",
            type=[
                "pdf",
                "ppt",
                "pptx",
                "mp4",
                "avi"
            ]
        )

        if uploaded_file is not None:

            st.success(
                f"Selected file: {uploaded_file.name}"
            )

        if st.button(
            "📤 Upload Lesson",
            type="primary",
            use_container_width=True
        ):

            if not title.strip() or not subject.strip():

                st.error(
                    "Please enter both lesson title and subject."
                )

            elif uploaded_file is None:

                st.error(
                    "Please select a learning material."
                )

            else:

                try:

                    save_lesson(
                        title.strip(),
                        subject.strip(),
                        uploaded_file
                    )

                    st.success(
                        "Lesson uploaded successfully!"
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Upload failed: {e}"
                    )

    # ======================================
    # TAB 2: VIEW LESSONS
    # ======================================

    with tab2:

        st.subheader("Available Learning Materials")

        lessons = get_lessons()

        if not lessons:

            st.info(
                "No learning materials uploaded yet."
            )

        else:

            st.write(
                f"📚 Total Lessons: {len(lessons)}"
            )

            st.divider()

            for lesson in lessons:

                lesson_id = lesson["lesson_id"]

                file_path = Path(
                    lesson["material_path"]
                )

                with st.expander(
                    f"📚 {lesson['title']} — {lesson['subject']}",
                    expanded=False
                ):

                    st.write(
                        f"**Lesson Title:** {lesson['title']}"
                    )

                    st.write(
                        f"**Subject:** {lesson['subject']}"
                    )

                    st.write(
                        f"**Material:** {file_path.name}"
                    )

                    st.divider()

                    if file_path.exists():

                        # STUDY MATERIAL VIEWER
                        display_study_material(file_path)

                        st.divider()

                        # DOWNLOAD ORIGINAL FILE
                        st.subheader(
                            "⬇️ Download Learning Material"
                        )

                        with open(file_path, "rb") as file:
                            file_bytes = file.read()

                        st.download_button(
                            label="Download Original Material",
                            data=file_bytes,
                            file_name=file_path.name,
                            key=f"download_lesson_{lesson_id}",
                            use_container_width=True
                        )

                    else:

                        st.error(
                            f"File not found: {file_path}"
                        )