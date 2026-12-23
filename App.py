
import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI Student Study Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Student Study Assistant 2.0")
st.caption("Your personal AI-powered learning companion")

# Gemini connection
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)
except Exception:
    client = None

MODEL = "gemini-3.8-flash"

def ask_ai(prompt):
    if client is None:
        return "API connection missing. Check Streamlit Secrets."
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text or "No response received. Try again."
    except Exception as e:
        return f"AI Error: {str(e)}"

# Student information
st.sidebar.header("Student Profile")
name = st.sidebar.text_input("Your name", "Student")

st.sidebar.markdown("---")
st.sidebar.info("Learn smarter with Gemini AI!")

# Main sections
planner, chat, summary, quiz, advice = st.tabs([
    "📅 Study Planner",
    "🤖 AI Chat",
    "📝 Notes Summary",
    "❓ Quiz Generator",
    "💡 AI Recommendations"
])

# 1. STUDY PLANNER
with planner:
    st.header("My Study Planner")

    subjects_text = st.text_input(
        "Enter subjects separated by commas",
        "Python, Maths, VLSI, MPMC"
    )

    hours = st.number_input(
        "Total study hours",
        min_value=1,
        max_value=24,
        value=8
    )

    subjects = list(dict.fromkeys(
        s.strip() for s in subjects_text.split(",") if s.strip()
    ))

    priorities = {}

    for subject in subjects:
        priorities[subject] = st.selectbox(
            f"Priority for {subject}",
            ["High", "Medium", "Low"],
            key=f"priority_{subject}"
        )

    if st.button("Generate My Study Plan"):
        weights = {"High": 3, "Medium": 2, "Low": 1}
        total_weight = sum(weights[p] for p in priorities.values())

        st.session_state.plan = [
            {
                "subject": s,
                "hours": round(
                    hours * weights[priorities[s]] / total_weight, 2
                )
            }
            for s in subjects
        ]

        st.session_state.plan_version = (
            st.session_state.get("plan_version", 0) + 1
        )

    if "plan" in st.session_state:
        st.subheader("Your Timetable")

        completed = 0

        for item in st.session_state.plan:
            subject = item["subject"]
            key = f"done_{st.session_state.plan_version}_{subject}"

            done = st.checkbox(
                f"{subject} — {item['hours']} hours completed",
                key=key
            )

            if done:
                completed += 1

        total = len(st.session_state.plan)
        progress = completed / total if total else 0

        st.progress(progress)
        st.metric("Study Progress", f"{progress * 100:.0f}%")
        st.write(f"Completed: {completed}/{total}")

# 2. AI CHAT
with chat:
    st.header("Ask Your AI Study Assistant")

    question = st.text_area(
        "Ask any study-related question",
        placeholder="Explain Python loops with examples..."
    )

    if st.button("Ask Gemini"):
        if question.strip():
            with st.spinner("Gemini is thinking..."):
                answer = ask_ai(
                    f"You are a friendly tutor helping {name}. "
                    f"Explain simply with examples:\n{question}"
                )
            st.markdown(answer)
        else:
            st.warning("Please enter a question.")

# 3. NOTES SUMMARIZER
with summary:
    st.header("Summarize Your Notes")

    notes = st.text_area(
        "Paste your study notes here",
        height=220
    )

    if st.button("Summarize Notes"):
        if notes.strip():
            with st.spinner("Summarizing..."):
                answer = ask_ai(
                    "Summarize these student notes into simple "
                    "bullet points. Include important definitions "
                    "and key concepts:\n" + notes
                )
            st.markdown(answer)
        else:
            st.warning("Please paste your notes.")

# 4. QUIZ GENERATOR
with quiz:
    st.header("Generate Practice Quiz")

    topic = st.text_input(
        "Enter a topic",
        placeholder="Example: Digital Electronics"
    )

    number = st.selectbox(
        "Number of questions",
        [5, 10, 15]
    )

    if st.button("Generate Quiz"):
        if topic.strip():
            with st.spinner("Preparing your quiz..."):
                answer = ask_ai(
                    f"Create {number} multiple-choice questions "
                    f"on {topic}. Give four options per question, "
                    "the correct answer and a short explanation."
                )
            st.markdown(answer)
        else:
            st.warning("Please enter a topic.")

# 5. AI RECOMMENDATIONS
with advice:
    st.header("Personalized Study Recommendations")

    weak_subject = st.text_input(
        "Which subject do you find difficult?"
    )

    available_time = st.number_input(
        "Daily available study time (hours)",
        min_value=1,
        max_value=24,
        value=3
    )

    if st.button("Get My Recommendations"):
        if weak_subject.strip():
            with st.spinner("Creating your study strategy..."):
                answer = ask_ai(
                    f"Create a practical study improvement plan "
                    f"for student {name}. Difficult subject: "
                    f"{weak_subject}. Available study time: "
                    f"{available_time} hours daily. "
                    "Give a daily schedule, learning tips, "
                    "revision strategy and practice activities."
                )
            st.markdown(answer)
        else:
            st.warning("Enter a subject first.")

st.markdown("---")
st.caption("AI Student Study Assistant 2.0 | Powered by Google Gemini")

