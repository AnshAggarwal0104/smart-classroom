# AI-Based Smart Classroom Assistant

An AI-powered classroom management prototype built with **Python, Streamlit, SQLite, and OpenCV**. The project is designed to help teachers manage students, record attendance, share learning material, answer student doubts, conduct MCQ examinations, and review academic performance from one dashboard.

> **Project status:** Development in progress. Some features may still be under implementation or testing. Update this README as each module is verified.

## Features

### Core modules
- **Student Management** – maintain student records and enrollment details.
- **Smart Attendance** – use a webcam and computer-vision face detection workflow to assist with attendance.
- **Digital Classroom** – organize and share lesson materials and learning resources.
- **AI Doubt Solver** – allow students to submit questions and receive AI-generated explanations.
- **MCQ Examination** – conduct multiple-choice tests and automatically calculate scores.
- **Results & Analytics** – review examination performance and attendance information.
- **Admin Authentication** – protect the application with an administrator login.

### Planned enhancements
- Hindi voice-based doubt submission and spoken Hindi answers.
- Whole-class photo attendance using face detection and face recognition.
- Teacher-created and published MCQ exams.

Only describe an enhancement as complete after it has been implemented and tested in your local project.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| Streamlit | Web application interface |
| SQLite | Local database |
| OpenCV | Image processing and face detection/recognition |
| Pandas | Data handling and analysis |
| Google Gemini API | AI-generated doubt-solving responses |
| SpeechRecognition | Speech-to-text for voice questions (if enabled) |
| gTTS | Hindi text-to-speech (if enabled) |

## Project Structure

The structure below is a suggested overview. Your actual folders and filenames may differ as development continues.

```text
smart-classroom/
│
├── app.py
├── create_admin.py
├── requirements.txt
│
├── database/
│   └── db.py
│
├── modules/
│   ├── auth.py
│   ├── students.py
│   ├── attendance.py
│   ├── digital_classroom.py
│   ├── doubt_solver.py
│   ├── examination.py
│   └── results.py
│
├── models/
│   ├── face_detection_yunet_2023mar.onnx
│   └── face_recognition_sface_2021dec.onnx
│
├── .streamlit/
│   └── secrets.toml
│
├── .gitignore
└── README.md
```

## Requirements

- Windows 10/11 (instructions below use Windows Command Prompt)
- Python 3.11
- pip
- Webcam (for webcam-based attendance)
- Internet connection for Gemini API and online speech services, if those features are enabled

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/AnshAggarwal0104/smart-classroom.git
cd smart-classroom
```

Replace the repository URL with your actual GitHub repository URL.

### 2. Create and activate a virtual environment

```bat
py -3.11 -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you do not yet have a `requirements.txt`, install the packages used by your current project and generate one:

```bash
pip freeze > requirements.txt
```

### 4. Configure API credentials

If your doubt solver uses the Gemini API, create:

```text
.streamlit/secrets.toml
```

Add your own API key:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"
```

Use a model name supported by your Gemini API account. **Never commit `secrets.toml` or share your API key.**

### 5. Run the application

From the project root, with the virtual environment activated:

```bash
streamlit run app.py
```

Open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Face Recognition Model Files

If you are using the YuNet and SFace workflow, download the model files from the official OpenCV Zoo repository and place them in the `models/` directory:

- YuNet face detector: `face_detection_yunet_2023mar.onnx`
- SFace face recognizer: `face_recognition_sface_2021dec.onnx`

OpenCV Zoo:
https://github.com/opencv/opencv_zoo

Do not assume that face recognition is operational merely because the model files are present. Enrolment, matching thresholds, image-quality checks, and teacher review must also be implemented and tested.

## Database

The application uses a local SQLite database. The database is created/initialized by the project's database setup code.

The local database file is intentionally excluded from Git because it can contain student records, attendance, exam attempts, and other private information. Back up the database securely before making schema changes.

## Privacy and Responsible Use

- Obtain appropriate permission before collecting or processing student photographs or biometric face data.
- Restrict access to student records, photos, face encodings, attendance, and examination results.
- Do not upload real student data, biometric data, API keys, or private database files to a public GitHub repository.
- Face recognition can make mistakes due to lighting, camera angle, occlusion, and image quality. A teacher should review suggested matches before attendance is finalized.
- Do not automatically treat an unrecognized face as a registered student or mark a student absent solely because a face was not detected in a photograph.
- Follow applicable institutional policies and privacy laws.

## Troubleshooting

### `streamlit` is not recognized

Activate the virtual environment and run:

```bash
python -m streamlit run app.py
```

### OpenCV or NumPy installation problems

Use the dependency versions tested by your project. For the current Windows/Python 3.11 setup, the following versions were previously used successfully:

```bash
pip install numpy==1.26.4 opencv-python==4.11.0.86 pyarrow==19.0.1
```

If you change package versions, test the webcam and all application modules again.

### Gemini API errors

- Confirm that `.streamlit/secrets.toml` exists.
- Check that the API key is valid and has not been exposed.
- Confirm that the configured model is available to your API account.
- Do not paste your API key into GitHub issues or public chats.

## Future Improvements

- Student-specific login and role-based access for teachers and students.
- Reliable face enrolment and whole-class attendance with teacher confirmation.
- Teacher exam creation, publishing, and exam history.
- Improved analytics and downloadable reports.
- Better validation, automated tests, and deployment documentation.

## Contributing

This is an educational project. Suggestions, bug reports, and improvements are welcome. Before submitting changes, test the affected module and ensure that no secrets, private student data, local databases, or biometric files are included.

## License

Choose a license before making the repository public. If you intend others to reuse or modify the project, consider adding an appropriate open-source license file.
