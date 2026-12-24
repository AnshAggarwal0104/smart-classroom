import streamlit as st
import cv2
import numpy as np
import pandas as pd
import json
import threading

from pathlib import Path
from datetime import datetime

from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
import av

from database.db import (
    get_students,
    create_attendance_session,
    get_active_sessions,
    get_completed_sessions,
    close_attendance_session,
    mark_attendance,
    get_session_attendance,
    get_attendance_summary
)

from models.face_model import (
    train_face_model,
    recognize_face,
    model_exists,
    load_face_detector,
    create_recognizer,
    MODEL_PATH,
    LABELS_PATH,
    FACE_SIZE,
    CONFIDENCE_THRESHOLD
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

def render_page_header():

    st.title("Smart Classroom Attendance")

    st.caption(
        "AI-powered student attendance management system"
    )

    st.divider()


# =====================================================
# LIVE FACE RECOGNITION PROCESSOR
# =====================================================

class ClassroomFaceProcessor(VideoProcessorBase):

    def __init__(self):

        self.detector = load_face_detector()

        self.recognizer = create_recognizer()

        self.recognizer.read(str(MODEL_PATH))

        with open(
            LABELS_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            self.label_to_student = json.load(file)

        self.recognized_ids = set()

        self.lock = threading.Lock()

        self.error = None

    def get_recognized_students(self):

        with self.lock:

            return list(self.recognized_ids)

    def recv(self, frame):

        image = frame.to_ndarray(
            format="bgr24"
        )

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:

            margin = int(0.15 * w)

            x1 = max(0, x - margin)
            y1 = max(0, y - margin)

            x2 = min(
                gray.shape[1],
                x + w + margin
            )

            y2 = min(
                gray.shape[0],
                y + h + margin
            )

            face = gray[y1:y2, x1:x2]

            face = cv2.resize(
                face,
                FACE_SIZE
            )

            try:

                label, confidence = self.recognizer.predict(
                    face
                )

                student_id = self.label_to_student.get(
                    str(label)
                )

                if (
                    student_id is not None
                    and confidence <= CONFIDENCE_THRESHOLD
                ):

                    color = (0, 255, 0)

                    display_text = (
                        f"{student_id} "
                        f"({confidence:.1f})"
                    )

                    with self.lock:
                        self.recognized_ids.add(
                            str(student_id)
                        )

                else:

                    color = (0, 0, 255)
                    display_text = "Unknown"

            except Exception:

                color = (0, 0, 255)
                display_text = "Unknown"

            cv2.rectangle(
                image,
                (x, y),
                (x + w, y + h),
                color,
                2
            )

            cv2.putText(
                image,
                display_text,
                (x, max(25, y - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

        cv2.putText(
            image,
            f"Faces Detected: {len(faces)}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )


# =====================================================
# TRAIN FACE MODEL
# =====================================================

def render_model_training():

    with st.expander(
        "Face Recognition Model Settings"
    ):

        col1, col2 = st.columns(2)

        with col1:

            if model_exists():

                st.success("Face model is ready.")

            else:

                st.warning("Face model is not trained.")

        with col2:

            if st.button(
                "Train / Update Face Model",
                width="stretch",
                key="train_model_button"
            ):

                with st.spinner(
                    "Training face recognition model..."
                ):

                    success, message = train_face_model()

                if success:
                    st.success(message)
                else:
                    st.error(message)


# =====================================================
# START NEW SESSION
# =====================================================

def render_new_session_form():

    st.subheader("Start New Session")

    if not model_exists():

        st.warning(
            "Please train the face recognition model "
            "before starting attendance."
        )

        return

    with st.form("new_attendance_session"):

        class_name = st.text_input(
            "Class Name",
            placeholder="Example: BCA 3rd Year"
        )

        subject = st.text_input(
            "Subject",
            placeholder="Example: Python Programming"
        )

        submitted = st.form_submit_button(
            "Start Attendance Session",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if not class_name.strip():

                st.error("Please enter the class name.")

            elif not subject.strip():

                st.error("Please enter the subject.")

            else:

                session_id = create_attendance_session(
                    subject=subject.strip(),
                    class_id=class_name.strip()
                )

                st.session_state[
                    "active_attendance_session"
                ] = session_id

                st.session_state[
                    f"processed_students_{session_id}"
                ] = []

                st.success(
                    "Attendance session started successfully."
                )

                st.rerun()


# =====================================================
# LIVE ATTENDANCE
# =====================================================

@st.fragment(run_every="1s")
def render_live_attendance(session_id, students, session_info):

    st.subheader("Live AI Attendance")

    st.success(
        f"Session Active: {session_info['class_id']} | "
        f"{session_info['subject']}"
    )

    st.info(
        "Keep the classroom camera running. "
        "Recognised students will be marked Present automatically."
    )

    student_lookup = {
        str(student["student_id"]): student
        for student in students
    }

    processed_key = (
        f"processed_students_{session_id}"
    )

    if processed_key not in st.session_state:
        st.session_state[processed_key] = []

    if "webrtc_streamer" not in globals():
        st.error("Webcam module is unavailable.")
        return

    ctx = webrtc_streamer(
        key=f"classroom_camera_{session_id}",
        video_processor_factory=ClassroomFaceProcessor,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

    if ctx.state.playing and ctx.video_processor:

        recognized_ids = (
            ctx.video_processor.get_recognized_students()
        )

        processed = st.session_state[processed_key]

        new_records = []

        for student_id in recognized_ids:

            if student_id in processed:
                continue

            student = student_lookup.get(student_id)

            if student is None:
                processed.append(student_id)
                continue

            success, message = mark_attendance(
                student_id=student_id,
                session_id=session_id,
                capture_method="Automatic LBPH Face Recognition",
                status="Present"
            )

            # Do not repeatedly try duplicate or failed IDs
            processed.append(student_id)

            if success:

                new_records.append(
                    student["name"]
                )

        st.session_state[processed_key] = processed

        if new_records:

            st.success(
                "Attendance marked: "
                + ", ".join(new_records)
            )

    elif not ctx.state.playing:

        st.warning(
            "Start the camera using the START button "
            "on the camera panel."
        )

    # ---------------------------------------------
    # ATTENDANCE SUMMARY
    # ---------------------------------------------

    summary = get_attendance_summary(
        session_id
    )

    records = get_session_attendance(
        session_id
    )

    st.divider()

    st.subheader("Attendance Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Students",
        len(students)
    )

    col2.metric(
        "Present",
        summary.get("present") or 0
    )

    col3.metric(
        "Not Yet Marked",
        max(
            0,
            len(students) - (summary.get("present") or 0)
        )
    )

    # ---------------------------------------------
    # LIVE ATTENDANCE TABLE
    # ---------------------------------------------

    st.subheader("Recognised Students")

    if records:

        df = pd.DataFrame(records)

        st.dataframe(
            df[
                [
                    "student_id",
                    "name",
                    "enrollment_no",
                    "date",
                    "time",
                    "status"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No students recognised yet. "
            "Start the camera and allow students to face it."
        )

    st.divider()

    # ---------------------------------------------
    # FINISH SESSION
    # ---------------------------------------------

    st.subheader("Finish Attendance")

    if st.button(
        "Finish Attendance Session",
        type="primary",
        use_container_width=True,
        key=f"finish_session_{session_id}"
    ):

        # Close session first so no more attendance
        # can be inserted into this session.
        closed = close_attendance_session(
            session_id
        )

        if closed:

            st.success(
                "Attendance session completed successfully."
            )

            st.session_state.pop(
                processed_key,
                None
            )

            st.session_state.pop(
                "active_attendance_session",
                None
            )

            st.rerun()

        else:

            st.error(
                "Unable to finish attendance session."
            )


# =====================================================
# COMPLETED SESSION CARDS
# =====================================================

def render_completed_sessions():

    st.subheader("Previous Attendance Sessions")

    sessions = get_completed_sessions()

    if not sessions:

        st.info(
            "No previous attendance sessions available."
        )

        return

    columns = st.columns(2)

    for index, session in enumerate(sessions):

        records = get_session_attendance(
            session["session_id"]
        )

        df = pd.DataFrame(records)

        column = columns[index % 2]

        with column:

            with st.container(border=True):

                st.markdown(
                    f"### {session['class_id']}"
                )

                st.write(
                    f"**Subject:** {session['subject']}"
                )

                st.caption(
                    f"Date: {session['session_date']}"
                )

                st.caption(
                    f"Started: {session['started_at']}"
                )

                st.caption(
                    f"Finished: {session['ended_at'] or 'N/A'}"
                )

                present_count = len(
                    df[
                        df["status"] == "Present"
                    ]
                ) if not df.empty else 0

                st.metric(
                    "Students Present",
                    present_count
                )

                if not df.empty:

                    report = df[
                        [
                            "student_id",
                            "name",
                            "enrollment_no",
                            "date",
                            "time",
                            "status",
                            "capture_method"
                        ]
                    ].copy()

                    report.columns = [
                        "Student ID",
                        "Student Name",
                        "Enrollment Number",
                        "Date",
                        "Time",
                        "Status",
                        "Capture Method"
                    ]

                    csv_data = report.to_csv(
                        index=False
                    ).encode("utf-8")

                    filename = (
                        f"attendance_"
                        f"{session['class_id']}_"
                        f"{session['session_date']}.csv"
                    )

                    st.download_button(
                        "Download Attendance CSV",
                        data=csv_data,
                        file_name=filename,
                        mime="text/csv",
                        use_container_width=True,
                        key=f"history_download_{session['session_id']}"
                    )

                else:

                    st.warning(
                        "No attendance records in this session."
                    )


# =====================================================
# MAIN ATTENDANCE PAGE
# =====================================================

def render_attendance_page():

    render_page_header()

    students = get_students()

    if not students:

        st.warning(
            "No students registered. "
            "Please register students first."
        )

        return

    # ---------------------------------------------
    # MODEL SETTINGS
    # ---------------------------------------------

    render_model_training()

    st.divider()

    # ---------------------------------------------
    # GET ACTIVE SESSIONS
    # ---------------------------------------------

    active_sessions = get_active_sessions()

    st.subheader("Attendance Session")

    if active_sessions:

        session_options = {
            (
                f"{session['class_id']} | "
                f"{session['subject']} | "
                f"{session['session_date']}"
            ): session
            for session in active_sessions
        }

        selected_label = st.selectbox(
            "Select Active Session",
            options=list(session_options.keys()),
            key="dashboard_active_session"
        )

        session_info = session_options[selected_label]

        session_id = session_info["session_id"]

        st.session_state[
            "active_attendance_session"
        ] = session_id

        render_live_attendance(
            session_id,
            students,
            session_info
        )

    else:

        st.info(
            "There is no active attendance session."
        )

        with st.expander(
            "Start New Session",
            expanded=True
        ):

            render_new_session_form()

    st.divider()

    # ---------------------------------------------
    # PREVIOUS SESSIONS
    # ---------------------------------------------

    render_completed_sessions()