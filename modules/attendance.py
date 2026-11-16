
import streamlit as st
import cv2
import numpy as np

from datetime import datetime, date
from database.db import get_connection, get_students

def detect_faces(image_bytes):

    # Convert uploaded camera image into OpenCV format
    image_array = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if frame is None:
        return None, 0

    # Load Haar Cascade model
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50)
    )

    # Draw rectangles around detected faces
    for (x, y, w, h) in faces:
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), len(faces)

def save_attendance(student_id, session_id):

    now = datetime.now()

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO attendance
            (student_id, session_id, date, time, status, capture_method)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                student_id,
                session_id,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S"),
                "Present",
                "Face detected + teacher verified"
            )
        )

        conn.commit()
        return True, "Attendance recorded successfully!"

    except Exception as e:
        return False, f"Attendance not recorded: {e}"

    finally:
        conn.close()

def get_attendance_records():

    conn = get_connection()

    records = conn.execute(
        """
        SELECT
            attendance.student_id,
            students.name,
            attendance.session_id,
            attendance.date,
            attendance.time,
            attendance.status,
            attendance.capture_method
        FROM attendance
        JOIN students
        ON attendance.student_id = students.student_id
        ORDER BY attendance.attendance_id DESC
        """
    ).fetchall()

    conn.close()

    return [dict(record) for record in records]

def render_attendance_page():

    st.title("📷 Smart Attendance System")

    st.write(
        "Capture a classroom image, detect faces, "
        "and let the teacher verify the student identity."
    )

    students = get_students()

    if not students:
        st.warning("Please register students first.")
        return

    # Session details
    session_id = st.text_input(
        "Class Session ID",
        value=f"CLASS-{date.today().strftime('%Y%m%d')}"
    )

    st.subheader("1. Capture Student Image")

    photo = st.camera_input(
        "Take a photograph using your webcam"
    )

    if photo is not None:

        annotated_image, face_count = detect_faces(
            photo.getvalue()
        )

        if annotated_image is None:
            st.error("Unable to process image.")
            return

        st.image(
            annotated_image,
            caption="Face Detection Result",
            use_container_width=True
        )

        st.metric("Faces Detected", face_count)

        if face_count > 0:

            st.success(
                "Face detected! Teacher verification is required."
            )

            st.subheader("2. Verify Student Identity")

            student_options = {
                f"{s['student_id']} - {s['name']}": s['student_id']
                for s in students
            }

            selected_student = st.selectbox(
                "Select the student",
                options=list(student_options.keys())
            )

            if st.button(
                "Mark Attendance",
                type="primary"
            ):

                if not session_id.strip():
                    st.error("Please enter a session ID.")

                else:

                    student_id = student_options[selected_student]

                    success, message = save_attendance(
                        student_id,
                        session_id.strip()
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        else:
            st.warning(
                "No face detected. Please capture another image."
            )

    st.divider()

    st.subheader("3. Attendance Records")

    records = get_attendance_records()

    if records:

        import pandas as pd

        df = pd.DataFrame(records)

        st.metric(
            "Total Attendance Records",
            len(df)
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Attendance CSV",
            df.to_csv(index=False),
            "attendance_records.csv",
            "text/csv"
        )

    else:
        st.info("No attendance records available yet.")