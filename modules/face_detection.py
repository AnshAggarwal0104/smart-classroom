
import cv2


def start_face_detection():

    # Load OpenCV face detector
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    if face_cascade.empty():
        print("Error loading face detection model!")
        return

    # Open webcam
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Cannot access webcam!")
        return

    print("Face Detection Started")
    print("Press Q to close the camera")

    while True:

        success, frame = camera.read()

        if not success:
            print("Failed to capture frame")
            break

        # Convert image to grayscale
        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        # Detect faces
        faces = face_cascade.detectMultiScale(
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

        # Display face count
        cv2.putText(
            frame,
            f"Faces Detected: {len(faces)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # Display webcam
        cv2.imshow(
            "AI Smart Classroom - Face Detection",
            frame
        )

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    start_face_detection()
