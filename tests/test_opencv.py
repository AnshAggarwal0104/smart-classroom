import cv2
import numpy as np

print("OpenCV Version:", cv2.__version__)
print("NumPy Version:", np.__version__)

if hasattr(cv2, "face"):
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    print("SUCCESS: LBPH Face Recognition is available!")
else:
    print("ERROR: OpenCV Face Recognition module not found.")