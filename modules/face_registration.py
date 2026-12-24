import streamlit as st
import cv2
import numpy as np

from pathlib import Path
from database.db import get_students


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

FACE_DIR = BASE_DIR / "data" / "student_faces"
FACE_DIR.mkdir(parents=True, exist_ok=True)


def get_student_face_dir(student_id):
    """Return the face-image folder for a student."""

    return FACE_DIR / student_id


def get_registered_face_count(student_id):
    """Count saved face photographs."""

    folder = get_student_face_dir(student_id)

    if not folder.exists():
        return 0

    return len(list(folder.glob("*.jpg")))


def extract_face(image_bytes):
    """Detect and extract exactly one face."""

    image_array = np.frombuffer(image_bytes, np.uint8)

    frame = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if frame is None:
        return None, "Unable to process photograph."

    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    if cascade.empty():
        return None, "Face detection model could not load."

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(80, 80)
    )

    if len(faces) == 0:
        return None, "No face detected. Try again."

    if len(faces) > 1:
        return None, "Multiple faces detected. Only one student should be in the photograph."

    x, y, w, h = faces[0]

    # Add a small margin around the face
    margin = int(0.15 * w)

    x1 = max(0, x - margin)
    y1 = max(0, y - margin)
    x2 = min(gray.shape[1], x + w + margin)
    y2 = min(gray.shape[0], y + h + margin)

    face = gray[y1:y2, x1:x2]

    # Normalize image dimensions
    face = cv2.resize(
        face,
        (200, 200)
    )

    return face, None


def render_face_registration_page():

    st.title("🧑‍💻 Student Face Registration")

    st.write(
        "Register student face photographs for "
        "automatic classroom attendance."
    )

    st.info(
        "Obtain student consent before collecting "
        "and storing biometric photographs."
    )

    students = get_students()

    if not students:
        st.warning("Please register students first.")
        return

    student_options = {
        f"{s['student_id']} - {s['name']}": s['student_id']
        for s in students
    }

    selected_student = st.selectbox(
        "Select Student",
        options=list(student_options.keys())
    )

    student_id = student_options[selected_student]

    face_count = get_registered_face_count(student_id)

    st.metric(
        "Registered Face Photographs",
        face_count
    )

    st.caption(
        "Recommended: 10–15 clear photographs "
        "with different facial angles and lighting."
    )

    st.subheader("Capture Student Face")

    # Change camera key after each successful capture
    refresh = st.session_state.get(
        "face_capture_refresh", 0
    )

    photo = st.camera_input(
        "Take a student photograph",
        key=f"face_camera_{student_id}_{refresh}"
    )

    if photo is not None:

        if st.button(
            "Save Face Photograph",
            type="primary"
        ):

            face, error = extract_face(
                photo.getvalue()
            )

            if error:
                st.error(error)

            else:

                folder = get_student_face_dir(
                    student_id
                )

                folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                existing_count = get_registered_face_count(
                    student_id
                )

                file_path = folder / (
                    f"face_{existing_count + 1:03d}.jpg"
                )

                if cv2.imwrite(
                    str(file_path),
                    face
                ):

                    st.success(
                        f"Face photograph {existing_count + 1} saved successfully!"
                    )

                    st.session_state.face_capture_refresh = (
                        refresh + 1
                    )

                    st.rerun()

                else:
                    st.error("Unable to save photograph.")

    st.divider()

    st.subheader("Registration Status")

    if face_count >= 10:
        st.success(
            "Student has enough photographs for initial model training."
        )
    else:
        st.warning(
            f"Please register at least {10 - face_count} more photographs."
        )