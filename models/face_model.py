import cv2
import json
import numpy as np

from pathlib import Path
from database.db import get_students


# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Student face photographs directory
FACE_DIR = BASE_DIR / "data" / "student_faces"


# Model storage directory
MODEL_DIR = BASE_DIR / "models" / "trained"

FACE_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "face_model.yml"
LABELS_PATH = MODEL_DIR / "face_labels.json"

FACE_SIZE = (200, 200)


# LBPH returns a distance: lower is a closer match.
# Calibrate this threshold using your own registered faces.
CONFIDENCE_THRESHOLD = 65.0


# --------------------------------------------------
# OPEN CV VALIDATION
# --------------------------------------------------


def check_opencv():

    required_functions = [
        "imread",
        "imdecode",
        "cvtColor",
        "CascadeClassifier",
        "resize",
    ]

    missing = [
        name for name in required_functions
        if not hasattr(cv2, name)
    ]

    if missing:
        raise RuntimeError(
            "Your OpenCV installation is incomplete. "
            f"Missing functions: {', '.join(missing)}. "
            "Uninstall all OpenCV packages and reinstall "
            "opencv-contrib-python in your active virtual environment."
        )

    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "OpenCV face module is unavailable. "
            "Install opencv-contrib-python, not only opencv-python."
        )

    if not hasattr(cv2.face, "LBPHFaceRecognizer_create"):
        raise RuntimeError(
            "LBPH recognizer is unavailable. "
            "Reinstall opencv-contrib-python."
        )


# --------------------------------------------------
# FACE DETECTOR
# --------------------------------------------------


def load_face_detector():

    check_opencv()

    cascade_path = (
        Path(cv2.data.haarcascades)
        / "haarcascade_frontalface_default.xml"
    )

    if not cascade_path.exists():
        raise FileNotFoundError(
            f"Face detection file not found: {cascade_path}"
        )

    detector = cv2.CascadeClassifier(str(cascade_path))

    if detector.empty():
        raise RuntimeError(
            "OpenCV could not load the Haar Cascade face detector."
        )

    return detector


# --------------------------------------------------
# LBPH RECOGNIZER
# --------------------------------------------------


def create_recognizer():

    check_opencv()

    return cv2.face.LBPHFaceRecognizer_create(
        radius=1,
        neighbors=8,
        grid_x=8,
        grid_y=8
    )


# --------------------------------------------------
# MODEL STATUS
# --------------------------------------------------


def model_exists():

    return MODEL_PATH.exists() and LABELS_PATH.exists()


# --------------------------------------------------
# GET STUDENT IDS FROM DATABASE
# --------------------------------------------------


def get_valid_student_ids():

    students = get_students()
    student_ids = set()

    for student in students:

        try:
            student_id = student["student_id"]
        except (TypeError, KeyError, IndexError):
            student_id = getattr(student, "student_id", None)

        if student_id is not None:
            student_ids.add(str(student_id))

    return student_ids


# --------------------------------------------------
# TRAIN FACE RECOGNITION MODEL
# --------------------------------------------------


def train_face_model():

    try:
        check_opencv()

        if not FACE_DIR.exists():
            return False, (
                f"Student face folder does not exist: {FACE_DIR}"
            )

        valid_student_ids = get_valid_student_ids()

        if not valid_student_ids:
            return False, "No students found in the database."

        training_images = []
        training_labels = []

        label_to_student = {}

        next_label = 0
        total_images = 0

        # Each student must have a folder named with their student_id.
        for student_id in sorted(valid_student_ids):

            student_folder = FACE_DIR / student_id

            if not student_folder.exists():
                continue

            image_files = []

            for extension in ("*.jpg", "*.jpeg", "*.png"):
                image_files.extend(student_folder.glob(extension))

            student_images = []

            for image_path in image_files:

                image = cv2.imread(
                    str(image_path),
                    cv2.IMREAD_GRAYSCALE
                )

                if image is None:
                    continue

                image = cv2.resize(image, FACE_SIZE)

                student_images.append(image)

            # Only assign a label if valid images were loaded.
            if not student_images:
                continue

            current_label = next_label
            next_label += 1

            label_to_student[str(current_label)] = student_id

            for image in student_images:

                training_images.append(image)
                training_labels.append(current_label)

                total_images += 1

        if len(label_to_student) < 2:
            return False, (
                "At least two students must have valid registered "
                "face images before training."
            )

        if total_images < 10:
            return False, (
                f"Only {total_images} valid face images were found. "
                "Register more face images before training."
            )

        MODEL_DIR.mkdir(parents=True, exist_ok=True)

        recognizer = create_recognizer()

        recognizer.train(
            training_images,
            np.array(training_labels, dtype=np.int32)
        )

        recognizer.save(str(MODEL_PATH))

        with open(LABELS_PATH, "w", encoding="utf-8") as file:
            json.dump(label_to_student, file, indent=4)

        return True, (
            f"Face model trained successfully! "
            f"{len(label_to_student)} students and "
            f"{total_images} images processed."
        )

    except Exception as error:

        return False, f"Face model training failed: {error}"


# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------


def load_trained_model():

    check_opencv()

    if not model_exists():
        raise FileNotFoundError(
            "Face model not found. Train the model first."
        )

    recognizer = create_recognizer()
    recognizer.read(str(MODEL_PATH))

    with open(LABELS_PATH, "r", encoding="utf-8") as file:
        label_to_student = json.load(file)

    return recognizer, label_to_student


# --------------------------------------------------
# RECOGNIZE FACE FROM IMAGE BYTES
# --------------------------------------------------


def recognize_face(image_bytes):

    try:
        check_opencv()

        recognizer, label_to_student = load_trained_model()

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        frame = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if frame is None:
            return None, "Could not read the camera image."

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        detector = load_face_detector()

        faces = detector.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(60, 60)
        )

        if len(faces) == 0:
            return None, "No face detected."

        if len(faces) > 1:
            return None, "Multiple faces detected. Please show one face."

        x, y, width, height = faces[0]

        # Add a small margin around the detected face.
        margin_x = int(width * 0.15)
        margin_y = int(height * 0.15)

        x1 = max(0, x - margin_x)
        y1 = max(0, y - margin_y)

        x2 = min(gray.shape[1], x + width + margin_x)
        y2 = min(gray.shape[0], y + height + margin_y)

        face = gray[y1:y2, x1:x2]

        if face.size == 0:
            return None, "Invalid face region detected."

        face = cv2.resize(face, FACE_SIZE)

        predicted_label, distance = recognizer.predict(face)

        student_id = label_to_student.get(str(predicted_label))

        if student_id is None:
            return None, "Unknown face."

        if distance > CONFIDENCE_THRESHOLD:
            return None, (
                f"Face not confidently recognized "
                f"(distance: {distance:.2f})."
            )

        return {
            "student_id": student_id,
            "confidence": float(distance)
        }, None

    except Exception as error:

        return None, f"Face recognition failed: {error}"