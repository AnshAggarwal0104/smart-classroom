
import streamlit as st
import speech_recognition as sr

from google import genai
from gtts import gTTS
from io import BytesIO
from datetime import datetime

from database.db import get_connection, get_students

def get_ai_answer(question):

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        return None, "Gemini API key is missing."

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
        You are a helpful AI teacher for school and college students.

        The student has asked a question in Hindi.

        Answer ONLY in simple, natural Hindi.

        Instructions:
        1. Explain the concept in easy Hindi.
        2. Use English technical terms where necessary.
        3. Give a practical example.
        4. Divide long explanations into short sections.
        5. End with a short summary.

        Student question:
        {question}
        """

        response = client.models.generate_content(
            model=st.secrets.get(
                "GEMINI_MODEL",
                "gemini-2.5-flash"
            ),
            contents=prompt
        )

        return response.text, None

    except Exception as e:
        return None, str(e)

def convert_speech_to_text(audio_bytes):

    recognizer = sr.Recognizer()

    try:
        audio_file = BytesIO(audio_bytes)

        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)

        question = recognizer.recognize_google(
            audio,
            language="hi-IN"
        )

        return question, None

    except sr.UnknownValueError:
        return None, "आवाज़ स्पष्ट नहीं थी। कृपया दोबारा बोलें।"

    except sr.RequestError as e:
        return None, f"Speech recognition service error: {e}"

    except Exception as e:
        return None, f"Audio processing error: {e}"

def convert_text_to_hindi_audio(text):

    try:
        audio_buffer = BytesIO()

        tts = gTTS(
            text=text,
            lang="hi",
            slow=False
        )

        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        return audio_buffer

    except Exception as e:
        st.error(f"Voice generation error: {e}")
        return None

def save_doubt(student_id, question, answer):

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO doubts
            (student_id, question_text, answer_text, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                student_id,
                question,
                answer,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        conn.commit()
        return True

    except Exception as e:
        st.error(f"Could not save doubt: {e}")
        return False

    finally:
        conn.close()

def render_doubt_solver_page():

    st.title("🤖 AI Hindi Voice Doubt Solver")

    st.write(
        "अपना सवाल हिंदी में बोलें। "
        "AI आपके सवाल का जवाब हिंदी में देगा और उसे सुनाएगा।"
    )

    students = get_students()

    if not students:
        st.warning("Please register students first.")
        return

    student_options = {
        f"{s['student_id']} - {s['name']}": s["student_id"]
        for s in students
    }

    selected_student = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    student_id = student_options[selected_student]

    st.divider()

    st.subheader("🎤 Option 1: Ask by Speaking Hindi")

    audio = st.audio_input(
        "अपना सवाल हिंदी में बोलें"
    )

    if audio is not None:

        if st.button("Convert Speech to Text"):

            with st.spinner("आपकी आवाज़ समझी जा रही है..."):

                question, error = convert_speech_to_text(
                    audio.getvalue()
                )

            if error:
                st.error(error)

            else:
                st.session_state["voice_question"] = question

                st.success("आपका सवाल समझ लिया गया है।")

    voice_question = st.session_state.get(
        "voice_question",
        ""
    )

    if voice_question:

        st.text_area(
            "Recognised Hindi Question",
            value=voice_question,
            disabled=True
        )

        if st.button(
            "Get Hindi Voice Answer",
            type="primary"
        ):

            with st.spinner("AI आपके सवाल का जवाब तैयार कर रहा है..."):

                answer, error = get_ai_answer(voice_question)

            if error:
                st.error(error)

            else:
                st.subheader("🤖 AI का जवाब")

                st.markdown(answer)

                audio_answer = convert_text_to_hindi_audio(answer)

                if audio_answer:
                    st.subheader("🔊 जवाब सुनें")

                    st.audio(
                        audio_answer,
                        format="audio/mp3"
                    )

                save_doubt(
                    student_id,
                    voice_question,
                    answer
                )

                st.success("आपका सवाल और जवाब सेव हो गया है।")

                st.session_state.pop("voice_question", None)

    st.divider()

    st.subheader("⌨️ Option 2: Type Your Question")

    typed_question = st.text_area(
        "अपना सवाल लिखें",
        placeholder="उदाहरण: आर्टिफिशियल इंटेलिजेंस क्या है?"
    )

    if st.button("Generate Written Answer"):

        if not typed_question.strip():
            st.warning("Please enter a question.")

        else:

            with st.spinner("AI जवाब तैयार कर रहा है..."):

                answer, error = get_ai_answer(
                    typed_question.strip()
                )

            if error:
                st.error(error)

            else:
                st.subheader("🤖 AI का जवाब")
                st.markdown(answer)

                audio_answer = convert_text_to_hindi_audio(answer)

                if audio_answer:
                    st.subheader("🔊 जवाब सुनें")

                    st.audio(
                        audio_answer,
                        format="audio/mp3"
                    )

                save_doubt(
                    student_id,
                    typed_question.strip(),
                    answer
                )

                st.success("Question and answer saved successfully.")

    st.divider()

    st.subheader("📚 Previous Doubts")

    conn = get_connection()

    try:
        records = conn.execute(
            """
            SELECT doubts.question_text,
                   doubts.answer_text,
                   doubts.created_at,
                   students.name
            FROM doubts
            LEFT JOIN students
            ON doubts.student_id = students.student_id
            ORDER BY doubts.doubt_id DESC
            LIMIT 20
            """
        ).fetchall()

    finally:
        conn.close()

    if records:

        for record in records:

            with st.expander(
                f"{record['name'] or 'Student'}: "
                f"{record['question_text'][:60]}"
            ):

                st.markdown(record["answer_text"])
                st.caption(record["created_at"])

    else:
        st.info("No previous doubts available.")