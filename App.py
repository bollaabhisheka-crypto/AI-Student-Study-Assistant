

import streamlit as st
import time
from google import genai

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="AI Student Study Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Student Study Assistant")
st.caption("Your personal AI-powered learning companion")

# ---------------- GEMINI API ----------------

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)
except Exception:
    client = None

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash"
]


def ask_ai(prompt):
    if client is None:
        return "API connection missing. Please check your Streamlit Secrets."

    last_error = ""

    for model in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response.text:
                    return response.text

                return "The AI did not return a response. Please try again."

            except Exception as e:
                last_error = str(e)
                error_upper = last_error.upper()

                temporary_error = any(
                    code in error_upper
                    for code in [
                        "503",
                        "UNAVAILABLE",
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "500",
                        "INTERNAL"
                    ]
                )

                if temporary_error and attempt == 0:
                    time.sleep(2)
                    continue

                break

    return (
        "Both AI models could not complete your request.\n\n"
        "Please try again later.\n\n"
        f"Technical details: {last_error[:500]}"
    )


# ---------------- SESSION STATE ----------------

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------------- TABS ----------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📅 Study Planner",
    "🤖 AI Chat",
    "📝 Notes Summary",
    "❓ Quiz Generator",
    "💡 AI Recommendations"
])


# ---------------- STUDY PLANNER ----------------

with tab1:
    st.header("📅 Your Study Planner")

    with st.form("task_form"):
        task_name = st.text_input("Enter your study task")

        priority = st.selectbox(
            "Select priority",
            ["High", "Medium", "Low"]
        )

        add_task = st.form_submit_button("Add Task")

        if add_task:
            if task_name.strip():
                st.session_state.tasks.append({
                    "name": task_name.strip(),
                    "priority": priority,
                    "done": False
                })
                st.success("Task added successfully!")
            else:
                st.warning("Please enter a task.")

    st.subheader("My Tasks")

    if st.session_state.tasks:
        for i, task in enumerate(st.session_state.tasks):
            col1, col2 = st.columns([4, 1])

            with col1:
                completed = st.checkbox(
                    f"{task['name']} ({task['priority']} Priority)",
                    value=task["done"],
                    key=f"task_{i}"
                )
                st.session_state.tasks[i]["done"] = completed

            with col2:
                if st.button("🗑️", key=f"delete_{i}"):
                    st.session_state.tasks.pop(i)
                    st.rerun()

        total = len(st.session_state.tasks)
        completed_count = sum(
            1 for task in st.session_state.tasks if task["done"]
        )

        progress = completed_count / total

        st.subheader("📊 Study Progress")
        st.progress(progress)

        st.write(
            f"Completed: {completed_count}/{total} tasks "
            f"({progress * 100:.0f}%)"
        )

    else:
        st.info("No tasks yet. Add your first study task above.")


# ---------------- AI CHAT ----------------

with tab2:
    st.header("🤖 AI Study Assistant")
    st.write("Ask questions and learn concepts in simple language.")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input("Ask your study question...")

    if user_question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("AI is thinking..."):
                answer = ask_ai(
                    "You are a friendly and helpful student tutor. "
                    "Explain concepts clearly using simple language, "
                    "examples, and step-by-step explanations.\n\n"
                    + user_question
                )
                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()


# ---------------- NOTES SUMMARY ----------------

with tab3:
    st.header("📝 Notes Summarizer")

    notes = st.text_area(
        "Paste your study notes here",
        height=250,
        placeholder="Paste your class notes or study material..."
    )

    if st.button("Summarize Notes"):
        if notes.strip():
            with st.spinner("Summarizing your notes..."):
                summary = ask_ai(
                    "Summarize these student notes in simple language. "
                    "Include important points, key definitions, "
                    "and a short revision summary.\n\n"
                    + notes
                )

            st.subheader("Your Summary")
            st.markdown(summary)
        else:
            st.warning("Please paste your notes first.")


# ---------------- QUIZ GENERATOR ----------------

with tab4:
    st.header("❓ AI Quiz Generator")

    subject = st.text_input(
        "Enter subject or topic",
        placeholder="Example: Python, Digital Electronics"
    )

    difficulty = st.selectbox(
        "Select difficulty",
        ["Easy", "Medium", "Hard"]
    )

    number = st.selectbox(
        "Number of questions",
        [5, 10, 15]
    )

    if st.button("Generate Quiz"):
        if subject.strip():
            with st.spinner("Creating your quiz..."):
                quiz = ask_ai(
                    f"Create {number} multiple-choice quiz questions "
                    f"about {subject}. Difficulty: {difficulty}. "
                    "Give four options (A, B, C, D) for each question. "
                    "Provide the correct answers and brief explanations "
                    "in a separate answer key at the end."
                )

            st.subheader("Your AI Quiz")
            st.markdown(quiz)
        else:
            st.warning("Please enter a subject or topic.")


# ---------------- AI RECOMMENDATIONS ----------------

with tab5:
    st.header("💡 Personalized Study Recommendations")

    student_subject = st.text_input(
        "What subject are you studying?"
    )

    weak_area = st.text_area(
        "Which topic do you find difficult?"
    )

    study_hours = st.slider(
        "How many hours can you study daily?",
        min_value=1,
        max_value=12,
        value=3
    )

    if st.button("Get Study Recommendations"):
        if student_subject.strip() and weak_area.strip():
            with st.spinner("Preparing your study plan..."):
                recommendation = ask_ai(
                    "Act as an academic study coach. Create a practical "
                    "personalized study plan for a student.\n"
                    f"Subject: {student_subject}\n"
                    f"Difficult topic: {weak_area}\n"
                    f"Daily available study hours: {study_hours}\n"
                    "Include a daily timetable, learning methods, "
                    "revision strategy, and practice suggestions."
                )

            st.subheader("Your Personalized Plan")
            st.markdown(recommendation)
        else:
            st.warning("Please enter your subject and difficult topic.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "AI Student Study Assistant Version 2.0 | "
    "Built with Python, Streamlit and Google Gemini"
)
