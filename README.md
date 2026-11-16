AI-Based Smart Classroom

A Python-based Proof of Concept (PoC) Smart Classroom application that combines computer vision, AI-powered learning assistance, attendance management, examinations, and student analytics within a unified Streamlit interface.

Designed for demonstration purposes with 24 sample student profiles, the system showcases how AI can enhance classroom management and student engagement.

Features
Student Management
Preloaded with 24 dummy student profiles
Stores:
Student ID
Student Name
Enrollment Number
Smart Attendance System
Webcam-based face detection using OpenCV Haar Cascades
Live face detection and capture
Volunteer confirmation and manual attendance override
Attendance logging with:
Student ID
Session ID
Timestamp
Status
Capture Method
Duplicate attendance prevention through database constraints
AI-Assisted Classroom
Interactive lesson screen
Previous / Next slide navigation
Support for:
PDF lesson materials
MP4 lecture videos
Downloadable learning resources
AI Doubt Solver
Extracts text from lesson PDFs
Uses Google Gemini (gemini-2.5-flash) for answering student questions
Built-in fallback course notes
Stores question-answer history in SQLite database
MCQ Examination System
10-question assessment
Four options per question
Simulated 10-minute exam timer
Automated evaluation
Results & Analytics
Automatic score calculation
Percentage generation
Student-wise performance tracking
Class-level analytics and summary metrics
Project Architecture
Plain Text
smart_classroom/
├── .env.example # Environment variable template
├── .env # Local environment variables
├── README.md # Project documentation
├── requirements.txt # Python dependencies
├── database.py # SQLite schema & seeding
├── cv_module.py # Face detection module
├── ai_tutor.py # Gemini API integration
├── app.py # Main Streamlit application
├── smart_classroom.db # SQLite database (generated automatically)
└── sample_data/
├── sample_lesson.pdf
└── sample_video.mp4
Technology Stack
Python 3.9+
Streamlit
OpenCV
SQLite
Google Gemini API
PyPDF Processing Libraries
Installation
Prerequisites
Python 3.9 or higher
Webcam
Google Gemini API Key
1. Navigate to Project Directory
Shell
cd smart_classroom
2. Create Virtual Environment
Shell
python -m venv venv

Activate environment:

Windows

Shell
venv\Scripts\activate

macOS/Linux

Shell
source venv/bin/activate
3. Install Dependencies
Shell
pip install -r requirements.txt

Note: If webcam display issues occur on desktop environments, use opencv-python instead of opencv-python-headless.

4. Configure Environment Variables

Copy the example file:

Shell
cp .env.example .env

Add your Gemini API key:

Shell
env isn’t fully supported. Syntax highlighting is based on Shell.
GEMINI_API_KEY=your_actual_gemini_api_key
5. Add Sample Media (Optional)

Place:

Plain Text
sample_data/sample_lesson.pdf
sample_data/sample_video.mp4

If these files are not provided, the application uses built-in lesson content.

6. Run the Application
Shell
streamlit run app.py

The database initializes automatically on first launch and populates:

24 sample students
1 sample lesson
10 MCQ questions
Database Schema

The application uses SQLite with the following tables:

Students
Column	Description
student_id	Primary Key
name	Student Name
enrollment_no	Enrollment Number
Attendance
Column	Description
attendance_id	Primary Key
student_id	Foreign Key
session_id	Session Identifier
date_time	Attendance Timestamp
status	Attendance Status
capture_method	Detection Method
Lessons
Column	Description
lesson_id	Primary Key
title	Lesson Title
subject	Subject
material_path	PDF Resource
video_path	Video Resource
Doubts
Column	Description
doubt_id	Primary Key
student_id	Foreign Key
question_text	Student Question
answer_text	AI Response
created_at	Timestamp
Questions

Stores MCQ question bank and answer keys.

Exam_Attempts

Stores exam submissions, scores, and percentages.

Responses

Stores individual question-wise responses and correctness.

Test Cases

The following validation scenarios were successfully verified:

Test ID	Module	Status
TC-01	Student Setup	Pass
TC-02	Attendance (CV)	Pass
TC-03	Attendance Storage	Pass
TC-04	Duplicate Prevention	Pass
TC-05	Lesson Navigation	Pass
TC-06	AI Doubt Solver	Pass
TC-07	MCQ Examination	Pass
TC-08	Results Analytics	Pass
Privacy & Safeguards
Uses only synthetic student profiles
Does not store real student biometric datasets
Clearly distinguishes face detection from full facial recognition
Supports manual identity verification
API credentials managed through environment variables
Secrets excluded from source code
Current Limitations

Face detection performance may degrade in:

Low lighting
Extreme head angles
Occlusions
Crowded frames

Student identity mapping requires volunteer confirmation or manual selection.

Streamlit timer updates only during user interactions.

PDF content retrieval currently uses direct context injection rather than vector search.

Future Enhancements

Face recognition using lightweight embeddings

InsightFace
face_recognition

Retrieval-Augmented Generation (RAG)

FAISS
all-MiniLM-L6-v2

Voice-based question submission

Web Speech API
OpenAI Whisper

Multi-chapter textbook support

Advanced classroom analytics