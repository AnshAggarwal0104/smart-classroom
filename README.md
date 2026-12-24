# 🎓 AI-Based Smart Classroom Assistant

An intelligent, AI-powered classroom management system built using **Python, Streamlit, SQLite, and OpenCV**.

The AI-Based Smart Classroom Assistant is designed to simplify classroom administration and improve the learning experience through student management, face-based attendance assistance, digital learning resources, AI-powered doubt solving, online examinations, and academic performance analytics.

The application brings essential classroom activities together in a single, user-friendly dashboard.

> **Project Status:** Active Development  
> This project is currently under development. Features are being implemented, integrated, and tested. Some functionalities may not yet be fully operational.

---

## ✨ Key Features

### 1. 👨‍🎓 Student Management
- Register and manage student information.
- Maintain student enrollment records.
- View and organize student details.
- Retrieve student information from the SQLite database.

### 2. 📸 Smart Attendance System
- Webcam-based face detection using OpenCV.
- Student face registration and photograph storage.
- LBPH-based face recognition.
- Attendance session management.
- Record and review student attendance.
- Support for attendance reports and analytics.

### 3. 📚 Digital Classroom
- Upload and manage classroom learning materials.
- Organize educational resources.
- Provide students with access to learning content.

### 4. 🤖 AI Doubt Solver
- Allow students to submit academic questions.
- Generate AI-powered explanations using Google Gemini API.
- Help students understand difficult topics.
- Planned support for Hindi voice-based questions and spoken answers.

### 5. 📝 MCQ Examination
- Conduct multiple-choice examinations.
- Automatically calculate examination scores.
- Store examination attempts and responses.
- Review student examination performance.

### 6. 📊 Results & Analytics
- Review examination results.
- Analyse student academic performance.
- View attendance information.
- Display classroom statistics through the dashboard.

### 7. 🔐 Admin Authentication
- Administrator authentication.
- Controlled access to administrative features.
- Planned expansion for teacher and student roles.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core programming language |
| Streamlit | Web application framework |
| SQLite | Database management |
| OpenCV | Face detection and image processing |
| OpenCV Contrib | LBPH face recognition |
| NumPy | Numerical and image-array operations |
| Pandas | Data processing and analytics |
| Google Gemini API | AI-powered doubt solving |
| SpeechRecognition | Planned voice input support |
| gTTS | Planned text-to-speech support |

---

## 📁 Project Structure

```text
smart-classroom/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── database/
│   └── db.py
│
├── modules/
│   ├── students.py
│   ├── attendance.py
│   ├── face_registration.py
│   ├── classroom.py
│   ├── doubt_solver.py
│   ├── examination.py
│   └── results.py
│
├── models/
│   └── trained/
│   │   ├── face_labels.json
│   │   └── face_model.yml
│   │
│   └── face_model.py
│
├── data/
│   └── student_faces/
|   └──lessons/
│
├── tests/
│   └── face_detection.py
|   └──test_opencv.py
│
└── .streamlit/
    └── secrets.toml
```

**Note:** The `data/`, `venv/`, local database, and `secrets.toml` files are excluded from Git using `.gitignore`. The structure above represents the local development setup; excluded folders will not necessarily appear in the GitHub repository.

---

## ⚙️ Requirements

Before installing the project, make sure you have:

- Windows 10 or Windows 11.
- Python 3.11.
- pip package manager.
- A webcam for face registration and webcam-based attendance.
- Internet connection for AI-powered services.
- A Google Gemini API key for the doubt solver, if enabled.

---

## 🚀 Installation and Setup

### Step 1: Clone the repository

Open Command Prompt or the VS Code terminal.

```bash
git clone https://github.com/AnshAggarwal0104/smart-classroom.git
```

Navigate into the project directory:

```bash
cd smart-classroom
```

Replace the repository URL if your GitHub repository uses a different address.

### Step 2: Create a virtual environment

```bash
py -3.11 -m venv venv
```

Activate the environment:

```bat
venv\Scripts\activate
```

### Step 3: Install dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required packages:

```bash
pip install -r requirements.txt
```

If the requirements file is not available, install the dependencies used by the project and generate it:

```bash
pip freeze > requirements.txt
```

### Step 4: Configure API credentials

If Google Gemini is enabled in the doubt solver, create the following file:

```text
.streamlit/secrets.toml
```

Add your API credentials:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"
```

Use a Gemini model supported by your API account.

**Security Warning:** Never upload your actual API key or `secrets.toml` file to GitHub.

### Step 5: Run the application

From the main project directory, execute:

```bash
python -m streamlit run app.py
```

The application will start locally.

Open the following address in your browser:

```text
http://localhost:8501
```

---

## 🧠 Face Registration and Recognition

The project uses OpenCV for face detection and an LBPH-based face recognition workflow.

### Face Registration
- Select a registered student.
- Capture student photographs using the webcam.
- Detect and extract the student's face.
- Normalize face images to 200 × 200 pixels.
- Store photographs in student-specific folders.

### Face Model Training
- Load registered student face photographs.
- Assign labels to student identities.
- Train the LBPH face recognition model.
- Save the trained model and label information.

### Smart Attendance
- Capture webcam frames.
- Detect and recognize registered faces.
- Match recognized identities with student records.
- Assist with attendance recording.

**Important:** Face recognition is not perfectly accurate. Recognition thresholds must be tested using real validation images. Teacher verification should be required before finalizing attendance. LBPH alone does not provide reliable liveness or anti-spoofing protection.

---

## 🗄️ Database Management

The project uses SQLite for local data storage.

The database is initialized through:

```python
create_tables()
```

The database module manages application records, including:

- Student information.
- Attendance sessions.
- Attendance records.
- Classroom lessons.
- Student doubts and questions.
- Examination attempts.
- Examination responses.
- Administrator records.

The local database is excluded from GitHub to protect student information and other private records.

---

## 🔒 Privacy and Security

Student information and biometric photographs must be handled responsibly.

- Obtain appropriate consent before collecting student photographs or biometric information.
- Never upload student photographs, face data, or private database files to a public repository.
- Keep API keys and passwords outside the source code.
- Restrict access to student records and examination results.
- Use teacher verification before confirming automatically suggested attendance.
- Securely back up the local database.
- Follow applicable institutional policies and privacy regulations.

---

## 🛠️ Troubleshooting

### 1. Streamlit command not recognized

Activate your virtual environment and execute:

```bash
python -m streamlit run app.py
```

### 2. OpenCV installation error

Install the OpenCV Contrib package if LBPH face recognition is required:

```bash
pip uninstall opencv-python opencv-python-headless opencv-contrib-python-headless -y
pip install opencv-contrib-python
```

Check the installation:

```bash
python -c "import cv2; print(cv2.__version__); print(hasattr(cv2, 'imread')); print(hasattr(cv2, 'face'))"
```

### 3. Database module not found

Make sure the project contains:

```text
database/
    __init__.py
    db.py
```

Run Streamlit from the root project directory:

```bash
python -m streamlit run app.py
```

### 4. Face photographs folder not found

Make sure the application uses the correct project-root path:

```python
BASE_DIR = Path(__file__).resolve().parent.parent

FACE_DIR = BASE_DIR / "data" / "student_faces"
```

### 5. Gemini API error

- Check your API key.
- Verify your `.streamlit/secrets.toml` file.
- Confirm that your configured Gemini model is available.
- Check your internet connection.

---

## 🔮 Future Enhancements

The following features are planned for future development:

- Hindi voice-based doubt submission.
- Spoken Hindi explanations using text-to-speech.
- Improved whole-class face recognition.
- More reliable face verification and anti-spoofing.
- Teacher-created and published examinations.
- Student and teacher login portals.
- Role-based access management.
- Advanced attendance and examination analytics.
- Downloadable academic performance reports.
- Cloud deployment and improved scalability.

---

## 🤝 Contributing

This project is developed for educational and learning purposes.

Suggestions, feedback, and improvements are welcome.

Before submitting changes:

1. Test the modified functionality.
2. Maintain the existing project structure.
3. Avoid committing API keys and credentials.
4. Do not upload private student information or biometric data.
5. Update documentation when adding new features.

---

## 📜 License

This project is currently an educational development project.

An open-source license can be added when the repository owner decides the terms under which others may use, modify, and distribute the project.

---

## 👨‍💻 Author

**Ansh Aggarwal**

AI-Based Smart Classroom Assistant

Built with Python, Streamlit, SQLite, and OpenCV.

**GitHub:** https://github.com/AnshAggarwal0104

---

⭐ If you find this project interesting, consider giving the repository a star!