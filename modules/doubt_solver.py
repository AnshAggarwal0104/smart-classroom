
import streamlit as st
from google import genai
from datetime import datetime
from database.db import get_connection, get_students

def get_ai_answer(question):
    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        return "Gemini API key is missing. Please configure it in .streamlit/secrets.toml."

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
        You are an AI teaching assistant for a school or college.

        Answer the student's question using:
        1. Simple and easy language.
        2. A clear explanation.
        3. A practical example wherever possible.
        4. Important points at the end.

        Student's question: {question}
        """

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return response.text or "No answer was generated."

    except Exception as e:
        return f"Unable to generate an answer. Error: {e}"

def save_doubt(student_id, question, answer):
    conn = get_connection()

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
    conn.close()

def render_doubt_solver_page():
    st.title("🤖 AI Doubt Solver")
    st.write("Ask a question and get an explanation from your AI teaching assistant.")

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

    question = st.text_area(
        "Enter your question",
        placeholder="Example: Explain machine learning with an example."
    )

    if st.button("Generate Answer", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("AI is preparing your answer..."):
                answer = get_ai_answer(question.strip())

            if answer.startswith("Unable to generate"):
                st.error(answer)
            elif answer.startswith("Gemini API key is missing"):
                st.error(answer)
            else:
                st.subheader("AI Answer")
                st.markdown(answer)

                save_doubt(
                    student_options[selected_student],
                    question.strip(),
                    answer
                )

                st.success("Your question and answer have been saved.")

    st.divider()
    st.subheader("Previous Doubts")

    conn = get_connection()
    records = conn.execute(
        """
        SELECT doubts.question_text, doubts.answer_text,
               doubts.created_at, students.name
        FROM doubts
        LEFT JOIN students
        ON doubts.student_id = students.student_id
        ORDER BY doubts.doubt_id DESC
        LIMIT 20
        """
    ).fetchall()
    conn.close()

    if records:
        for record in records:
            with st.expander(
                f"{record['name'] or 'Student'}: {record['question_text'][:60]}"
            ):
                st.markdown(record["answer_text"])
                st.caption(record["created_at"])
    else:
        st.info("No previous doubts available.")