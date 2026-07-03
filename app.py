import streamlit as st
from quiz_engine import (
    extract_text_from_pdf,
    generate_quiz,
    record_result,
    prioritize_weak_questions,
)
from pdf_export import create_quiz_pdf

st.set_page_config(page_title="Study Quiz Generator", page_icon="📚")
st.title("📚 Study Material → Quiz Generator")
st.write("Upload your notes (PDF) and get an instant, personalized practice quiz.")

uploaded_file = st.file_uploader("Upload PDF", type="pdf")
num_q = st.slider("Number of questions", 3, 10, 5)

difficulty = st.selectbox("Difficulty level", ["All", "Easy", "Medium", "Hard"])
difficulty_filter = None if difficulty == "All" else difficulty

if uploaded_file:
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    text = extract_text_from_pdf("temp.pdf")

    if st.button("Generate Quiz"):
        with st.spinner("Generating questions..."):
            quiz = generate_quiz(text, num_q, difficulty_filter)
            quiz = prioritize_weak_questions(quiz)

        if not quiz:
            st.warning("No sentences matched that difficulty level. Try 'All' or fewer questions.")
        else:
            st.session_state["quiz"] = quiz

if "quiz" in st.session_state:
    st.subheader("Your Quiz")
    quiz = st.session_state["quiz"]
    user_answers = []

    for i, q in enumerate(quiz):
        st.caption(f"Difficulty: {q['difficulty']}")
        ans = st.text_input(f"Q{i+1}: {q['question']}", key=f"q{i}")
        user_answers.append(ans)

    if st.button("Submit Quiz"):
        score = 0
        for i, q in enumerate(quiz):
            correct = user_answers[i].strip().lower() == q["answer"].strip().lower()
            record_result(q["question"], correct)
            if correct:
                score += 1
        st.success(f"Score: {score}/{len(quiz)}")
        with st.expander("See correct answers"):
            for q in quiz:
                st.write(f"**{q['question']}** → {q['answer']} _({q['difficulty']})_")

    if st.button("Download Quiz as PDF"):
        pdf_path = create_quiz_pdf(quiz)
        with open(pdf_path, "rb") as f:
            st.download_button("Click to download PDF", data=f, file_name="quiz.pdf", mime="application/pdf")
