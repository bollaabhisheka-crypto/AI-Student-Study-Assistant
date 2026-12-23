
import streamlit as st

st.set_page_config(
    page_title="AI Student Study Assistant",
    page_icon="📚",
    layout="centered"
)

if "plan" not in st.session_state:
    st.session_state.plan = []

if "generation" not in st.session_state:
    st.session_state.generation = 0

st.title("📚 AI Student Study Assistant")
st.write("Your personal smart study planner.")

st.sidebar.title("About")
st.sidebar.write("Plan your studies and track your progress.")

st.header("👨‍🎓 Student Details")

name = st.text_input("Enter your name")

subjects_input = st.text_input(
    "Enter subjects separated by commas",
    placeholder="Python, Maths, VLSI, MPMC"
)

hours = st.number_input(
    "Available study hours",
    min_value=0.5,
    max_value=24.0,
    value=5.0,
    step=0.5
)

subjects = list(dict.fromkeys(
    s.strip() for s in subjects_input.split(",") if s.strip()
))

weights = {"High": 3, "Medium": 2, "Low": 1}
priorities = {}

if subjects:
    st.subheader("⭐ Set Subject Priorities")

    for i, subject in enumerate(subjects):
        priorities[subject] = st.selectbox(
            "Priority for " + subject,
            ["High", "Medium", "Low"],
            key=f"priority_{i}"
        )

if st.button("Generate My Study Plan"):
    if not name.strip():
        st.error("Please enter your name.")
    elif not subjects:
        st.error("Please enter at least one subject.")
    else:
        total_weight = sum(
            weights[priorities[s]] for s in subjects
        )

        plan = []

        for subject in subjects:
            allocated = (
                hours * weights[priorities[subject]]
                / total_weight
            )

            plan.append({
                "subject": subject,
                "priority": priorities[subject],
                "hours": allocated
            })

        st.session_state.generation += 1
        st.session_state.plan = plan
        st.session_state.student = name

if st.session_state.plan:
    st.divider()
    st.header(
        st.session_state.student + "'s Study Timetable"
    )

    for item in st.session_state.plan:
        st.write(
            f"**{item['subject']}** | "
            f"{item['priority']} priority | "
            f"{item['hours']:.2f} hours"
        )

    st.divider()
    st.header("✅ Study Progress Tracker")

    completed = 0
    plan = st.session_state.plan
    generation = st.session_state.generation

    for i, item in enumerate(plan):
        done = st.checkbox(
            "Completed: " + item["subject"],
            key=f"done_{generation}_{i}"
        )

        if done:
            completed += 1

    total = len(plan)
    pending = total - completed
    progress = completed / total

    st.subheader("📊 Your Progress")
    st.progress(progress)

    st.metric("Completion", f"{progress * 100:.0f}%")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total", total)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)

    st.success("Keep learning and keep growing! 🚀")

