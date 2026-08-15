import json
import random

import streamlit as st

from utils.pdf_reader import extract_text
from utils.summarizer import generate_summary
from utils.quiz_generator import generate_quiz
from utils.flashcards import generate_flashcards


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="StudyBuddy AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# SESSION STATE
# =========================================================

DEFAULT_STATE = {

    "pdf_text": None,
    "file_name": None,

    "summary": None,

    "quiz": None,
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_scored": False,

    "flashcards": None,
    "flashcard_index": 0,
    "flashcard_show_answer": False,

    "dark_mode": True,

    "quizzes_taken": 0,
    "best_score": 0,
    "flashcards_reviewed": 0

}


for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =========================================================
# LOAD EXTERNAL CSS
# =========================================================

def load_css():

    try:

        with open(
            "assets/style.css",
            "r",
            encoding="utf-8"
        ) as f:

            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )

    except FileNotFoundError:

        st.warning(
            "⚠️ assets/style.css not found."
        )


def apply_theme_override():

    if st.session_state.dark_mode:

        return

    st.markdown(
        """
<style>
:root {
    --ink: #f7f3ea;
    --ink-soft: #efe8d6;
    --surface: rgba(20, 18, 30, 0.035);
    --surface-strong: rgba(20, 18, 30, 0.065);
    --border: rgba(20, 18, 30, 0.10);
    --border-strong: rgba(20, 18, 30, 0.20);
    --text: #201c2c;
    --text-dim: rgba(32, 28, 44, 0.70);
    --text-faint: rgba(32, 28, 44, 0.48);
    --violet: #7c3aed;
    --violet-soft: #6d28d9;
    --indigo: #4f46e5;
    --amber: #b8770f;
    --amber-soft: #92600c;
    --shadow-soft: 0 10px 26px rgba(32, 28, 44, 0.12);
    --shadow-glow: 0 0 0 1px rgba(124, 58, 237, 0.14), 0 16px 32px rgba(79, 70, 229, 0.14);
}
.stApp {
    background:
        radial-gradient(1100px 520px at 8% -6%, rgba(124, 58, 237, 0.08), transparent 60%),
        radial-gradient(900px 480px at 100% 0%, rgba(79, 70, 229, 0.07), transparent 55%),
        radial-gradient(700px 500px at 50% 100%, rgba(184, 119, 15, 0.05), transparent 60%),
        var(--ink);
}
.hero-title, .sidebar-title {
    -webkit-text-fill-color: initial;
    background: linear-gradient(100deg, var(--text) 20%, var(--violet) 60%, var(--amber) 90%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stButton > button, .stButton > button p {
    color: #ffffff !important;
}
</style>
""",
        unsafe_allow_html=True
    )


load_css()
apply_theme_override()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">📚 StudyBuddy AI</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Your AI-powered study companion"
    )

    st.toggle(
        "🌙 Dark mode",
        key="dark_mode",
        help="Switch between the midnight and parchment themes."
    )

    st.divider()

    st.markdown(
        '<div class="stats-heading">📊 Your Session</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
<div class="stat-grid">

<div class="stat-pill">
<div class="stat-pill-value">{st.session_state.quizzes_taken}</div>
<div class="stat-pill-label">Quizzes taken</div>
</div>

<div class="stat-pill">
<div class="stat-pill-value">{st.session_state.best_score}%</div>
<div class="stat-pill-label">Best score</div>
</div>

<div class="stat-pill">
<div class="stat-pill-value">{st.session_state.flashcards_reviewed}</div>
<div class="stat-pill-label">Cards reviewed</div>
</div>

</div>
""",
        unsafe_allow_html=True
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "📄 Upload your study PDF",
        type=["pdf"],
        help=(
            "Upload lecture notes, study material "
            "or textbook PDFs."
        )
    )

    st.divider()

    st.markdown("### 🧠 AI Tools")

    st.markdown("📄 **Smart Notes**")
    st.caption(
        "Read clean extracted PDF content."
    )

    st.markdown("📝 **AI Summary**")
    st.caption(
        "Generate an exam-friendly summary."
    )

    st.markdown("🧠 **Interactive Quiz**")
    st.caption(
        "Test your knowledge with MCQs."
    )

    st.markdown("🃏 **AI Flashcards**")
    st.caption(
        "Create smart revision cards."
    )

    st.divider()

    st.caption(
        "🔐 Powered by Gemini AI"
    )


# =========================================================
# HERO
# =========================================================

st.markdown(
    """
<div class="hero">

<div class="hero-title">
📚 StudyBuddy AI
</div>

<div class="hero-subtitle">
Upload your study material and transform it into
summaries, quizzes and intelligent flashcards using AI.
</div>

</div>
""",
    unsafe_allow_html=True
)


# =========================================================
# LANDING PAGE
# =========================================================

if uploaded_file is None:

    st.markdown(
        '<div class="section-heading">'
        '🚀 Your AI Study Workspace'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    # -----------------------------------------------------
    # SMART NOTES
    # -----------------------------------------------------

    with col1:

        st.markdown(
            """
<div class="feature-card">

<div class="feature-icon">
📄
</div>

<div class="feature-title">
Smart Notes
</div>

<div class="feature-text">
Extract and review text directly from
your study PDF.
</div>

</div>
""",
            unsafe_allow_html=True
        )

    # -----------------------------------------------------
    # AI QUIZ
    # -----------------------------------------------------

    with col2:

        st.markdown(
            """
<div class="feature-card">

<div class="feature-icon">
🧠
</div>

<div class="feature-title">
AI Quiz
</div>

<div class="feature-text">
Generate interactive MCQs and track
your learning performance.
</div>

</div>
""",
            unsafe_allow_html=True
        )

    # -----------------------------------------------------
    # FLASHCARDS
    # -----------------------------------------------------

    with col3:

        st.markdown(
            """
<div class="feature-card">

<div class="feature-icon">
🃏
</div>

<div class="feature-title">
AI Flashcards
</div>

<div class="feature-text">
Turn important concepts into smart
revision cards.
</div>

</div>
""",
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="section-heading">'
        '⚡ How It Works'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
<div class="step-row">

<div class="step-item">
<div class="step-number">01</div>
<div class="step-title">Upload</div>
<div class="step-text">Drop a PDF of your notes, slides or textbook in the sidebar.</div>
</div>

<div class="step-connector"></div>

<div class="step-item">
<div class="step-number">02</div>
<div class="step-title">Generate</div>
<div class="step-text">Pick a summary, quiz or flashcard set — AI builds it in seconds.</div>
</div>

<div class="step-connector"></div>

<div class="step-item">
<div class="step-number">03</div>
<div class="step-title">Study</div>
<div class="step-text">Revise, test yourself, and track your session stats as you go.</div>
</div>

</div>
""",
        unsafe_allow_html=True
    )

    st.markdown(
        """
<div class="upload-nudge">
👈 Upload a PDF from the sidebar to start your AI-powered study session.
</div>
""",
        unsafe_allow_html=True
    )

    st.stop()


# =========================================================
# PDF EXTRACTION
# =========================================================

if (
    st.session_state.file_name != uploaded_file.name
    or st.session_state.pdf_text is None
):

    with st.spinner(
        "📖 Reading your PDF..."
    ):

        try:

            extracted_text = extract_text(
                uploaded_file
            )

            st.session_state.pdf_text = (
                extracted_text
            )

            st.session_state.file_name = (
                uploaded_file.name
            )

            # Reset previous AI results
            st.session_state.summary = None

            st.session_state.quiz = None
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False

            st.session_state.flashcards = None
            st.session_state.flashcard_index = 0
            st.session_state.flashcard_show_answer = False

        except Exception as e:

            st.error(
                f"❌ Unable to read this PDF: {str(e)}"
            )

            st.stop()


text = st.session_state.pdf_text


# =========================================================
# EMPTY PDF CHECK
# =========================================================

if not text or not text.strip():

    st.error(
        "❌ No readable text was found in this PDF."
    )

    st.stop()


# =========================================================
# SUCCESS MESSAGE
# =========================================================

st.success(
    f"✅ PDF loaded successfully — "
    f"{uploaded_file.name}"
)


# =========================================================
# DOCUMENT METRICS
# =========================================================

total_words = len(
    text.split()
)

total_chars = len(
    text
)

total_lines = len(
    text.splitlines()
)


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "📄 Words",
        f"{total_words:,}"
    )


with col2:

    st.metric(
        "🔤 Characters",
        f"{total_chars:,}"
    )


with col3:

    st.metric(
        "📑 Lines",
        f"{total_lines:,}"
    )


with col4:

    st.metric(
        "🤖 AI Tools",
        "3"
    )


st.divider()


# =========================================================
# TABS
# =========================================================

tab_notes, tab_summary, tab_quiz, tab_flashcards = st.tabs(
    [
        "📄 Notes",
        "📝 AI Summary",
        "🧠 AI Quiz",
        "🃏 Flashcards"
    ]
)


# =========================================================
# NOTES TAB
# =========================================================

with tab_notes:

    st.markdown(
        '<div class="section-heading">'
        '📄 Extracted Study Notes'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Review the clean text extracted from "
        "your uploaded PDF."
    )

    st.text_area(
        "Document Content",
        text[:15000],
        height=450,
        label_visibility="collapsed"
    )

    if len(text) > 15000:

        st.warning(
            "⚠️ Only the first 15,000 characters "
            "are displayed."
        )


# =========================================================
# SUMMARY TAB
# =========================================================

with tab_summary:

    st.markdown(
        '<div class="section-heading">'
        '📝 AI Study Summary'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Generate a concise, exam-friendly "
        "summary from your notes."
    )

    if st.button(
        "✨ Generate AI Summary",
        key="summary_button"
    ):

        with st.spinner(
            "🤖 StudyBuddy is analyzing your notes..."
        ):

            try:

                summary = generate_summary(
                    text
                )

                st.session_state.summary = (
                    summary
                )

            except Exception as e:

                st.error(
                    f"❌ Summary generation failed: "
                    f"{str(e)}"
                )

    if st.session_state.summary:

        st.markdown(
            "### 📚 Your Summary"
        )

        st.markdown(
            st.session_state.summary
        )

        st.divider()

        st.download_button(
            label="📥 Download Summary",
            data=st.session_state.summary,
            file_name="StudyBuddy_AI_Summary.txt",
            mime="text/plain",
            key="download_summary"
        )


# =========================================================
# QUIZ TAB
# =========================================================

with tab_quiz:

    st.markdown(
        '<div class="section-heading">'
        '🧠 AI Quiz Challenge'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Customize your quiz and test your knowledge."
    )

    # -----------------------------------------------------
    # QUIZ SETTINGS
    # -----------------------------------------------------

    settings_col1, settings_col2 = st.columns(2)


    with settings_col1:

        question_count = st.selectbox(
            "🔢 Number of Questions",
            [5, 10, 15],
            index=0,
            key="question_count"
        )


    with settings_col2:

        quiz_difficulty = st.selectbox(
            "🎚️ Difficulty",
            [
                "Easy",
                "Medium",
                "Hard"
            ],
            index=1,
            key="quiz_difficulty"
        )


    st.divider()


    # -----------------------------------------------------
    # GENERATE QUIZ
    # -----------------------------------------------------

    if st.button(
        "🎯 Generate New Quiz",
        key="quiz_button"
    ):

        st.session_state.quiz = None
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.session_state.quiz_scored = False

        with st.spinner(
            f"🧠 Creating {question_count} "
            f"{quiz_difficulty.lower()} questions..."
        ):

            try:

                quiz = generate_quiz(
                    text,
                    question_count=question_count,
                    difficulty=quiz_difficulty
                )

                st.session_state.quiz = (
                    quiz
                    if quiz
                    else []
                )

            except Exception as e:

                st.session_state.quiz = []

                st.error(
                    f"❌ Quiz generation failed: "
                    f"{str(e)}"
                )


    # -----------------------------------------------------
    # QUIZ DISPLAY
    # -----------------------------------------------------

    if st.session_state.quiz:

        quiz = st.session_state.quiz

        total_questions = len(
            quiz
        )

        st.markdown(
            f"### 📝 {total_questions} Questions • "
            f"{quiz_difficulty}"
        )

        st.info(
            "💡 Select one answer for every question, "
            "then submit the quiz."
        )


        # -------------------------------------------------
        # PROGRESS
        # -------------------------------------------------

        answered = sum(
            1
            for answer
            in st.session_state.quiz_answers.values()
            if answer
        )

        progress = (
            answered / total_questions
            if total_questions
            else 0
        )

        st.progress(
            progress,
            text=(
                f"Progress: "
                f"{answered}/{total_questions} answered"
            )
        )

        st.divider()


        # -------------------------------------------------
        # QUESTIONS
        # -------------------------------------------------

        for i, question in enumerate(
            quiz,
            start=1
        ):

            question_text = question.get(
                "question",
                "Question unavailable"
            )

            st.markdown(
                f"#### Q{i}. {question_text}"
            )

            options = question.get(
                "options",
                []
            )

            if options:

                selected_option = st.radio(
                    "Choose your answer:",
                    options,
                    key=f"quiz_question_{i}",
                    index=None
                )

                st.session_state.quiz_answers[i] = (
                    selected_option
                )

            else:

                st.error(
                    "⚠️ Options unavailable "
                    "for this question."
                )

            st.divider()


        # -------------------------------------------------
        # SUBMIT QUIZ
        # -------------------------------------------------

        if st.button(
            "🏆 Submit Quiz",
            key="submit_quiz"
        ):

            st.session_state.quiz_submitted = True


        # -------------------------------------------------
        # RESULTS
        # -------------------------------------------------

        if st.session_state.quiz_submitted:

            score = 0
            attempted = 0


            for i, question in enumerate(
                quiz,
                start=1
            ):

                user_answer = (
                    st.session_state
                    .quiz_answers
                    .get(i)
                )

                correct_answer = question.get(
                    "answer"
                )

                if user_answer:

                    attempted += 1

                if user_answer == correct_answer:

                    score += 1


            total = len(
                quiz
            )

            percentage = (
                int(
                    (score / total) * 100
                )
                if total
                else 0
            )

            if not st.session_state.quiz_scored:

                st.session_state.quizzes_taken += 1

                st.session_state.best_score = max(
                    st.session_state.best_score,
                    percentage
                )

                st.session_state.quiz_scored = True


            st.divider()

            st.markdown(
                "## 🏆 Quiz Result"
            )


            result_col1, result_col2, result_col3 = (
                st.columns(3)
            )


            with result_col1:

                st.metric(
                    "🎯 Score",
                    f"{score}/{total}"
                )


            with result_col2:

                st.metric(
                    "📊 Percentage",
                    f"{percentage}%"
                )


            with result_col3:

                st.metric(
                    "✍️ Attempted",
                    f"{attempted}/{total}"
                )


            # -------------------------------------------------
            # PERFORMANCE
            # -------------------------------------------------

            if percentage >= 80:

                st.markdown(
                    """
<div class="celebration-banner">
<span class="celebration-emoji">🎉</span>
<div>
<div class="celebration-title">Excellent work!</div>
<div class="celebration-text">Your preparation is looking strong — keep this streak going.</div>
</div>
</div>
""",
                    unsafe_allow_html=True
                )

            elif percentage >= 60:

                st.info(
                    "👍 Good job! Keep revising "
                    "and practicing."
                )

            elif percentage >= 40:

                st.warning(
                    "📚 You're getting there. "
                    "Review your notes once more."
                )

            else:

                st.error(
                    "💪 Keep practicing! "
                    "Revise the notes and try again."
                )


            st.divider()


            # -------------------------------------------------
            # ANSWER REVIEW
            # -------------------------------------------------

            st.markdown(
                "### 📋 Answer Review"
            )


            for i, question in enumerate(
                quiz,
                start=1
            ):

                user_answer = (
                    st.session_state
                    .quiz_answers
                    .get(i)
                )

                correct_answer = question.get(
                    "answer",
                    "Answer unavailable"
                )


                if user_answer == correct_answer:

                    st.success(
                        f"Q{i} ✅ Correct — "
                        f"{correct_answer}"
                    )

                else:

                    displayed_answer = (
                        user_answer
                        if user_answer
                        else "Not attempted"
                    )

                    st.error(
                        f"Q{i} ❌ Your answer: "
                        f"{displayed_answer}"
                    )

                    st.info(
                        f"Correct answer: "
                        f"{correct_answer}"
                    )


            st.divider()


            # -------------------------------------------------
            # RETAKE
            # -------------------------------------------------

            if st.button(
                "🔄 Retake Quiz",
                key="retake_quiz"
            ):

                st.session_state.quiz = None
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_scored = False

                st.rerun()


    elif st.session_state.quiz == []:

        st.warning(
            "⚠️ Quiz could not be generated. "
            "Try another difficulty or generate again."
        )


    else:

        st.info(
            "👆 Select your quiz settings and click "
            "**Generate New Quiz**."
        )


# =========================================================
# PREMIUM FLASHCARDS TAB
# =========================================================

with tab_flashcards:

    st.markdown(
        '<div class="section-heading">'
        '🃏 AI Flashcards'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Turn your study material into "
        "intelligent revision cards."
    )


    # -----------------------------------------------------
    # FLASHCARD SETTINGS
    # -----------------------------------------------------

    settings_col1, settings_col2 = st.columns(2)


    with settings_col1:

        flashcard_count = st.selectbox(
            "🔢 Number of Flashcards",
            [
                5,
                8,
                10,
                15,
                20
            ],
            index=1,
            key="flashcard_count"
        )


    with settings_col2:

        flashcard_difficulty = st.selectbox(
            "🎚️ Difficulty",
            [
                "Easy",
                "Medium",
                "Hard"
            ],
            index=1,
            key="flashcard_difficulty"
        )


    st.divider()


    # -----------------------------------------------------
    # GENERATE FLASHCARDS
    # -----------------------------------------------------

    if st.button(
        "✨ Generate Smart Flashcards",
        key="flashcard_button"
    ):

        st.session_state.flashcards = None

        st.session_state.flashcard_index = 0

        st.session_state.flashcard_show_answer = False


        with st.spinner(
            f"🃏 Creating {flashcard_count} "
            f"{flashcard_difficulty.lower()} flashcards..."
        ):

            try:

                flashcards = generate_flashcards(
                    text,
                    card_count=flashcard_count,
                    difficulty=flashcard_difficulty
                )

                st.session_state.flashcards = (
                    flashcards
                    if flashcards
                    else []
                )

            except Exception as e:

                st.session_state.flashcards = []

                st.error(
                    f"❌ Flashcard generation failed: "
                    f"{str(e)}"
                )


    # -----------------------------------------------------
    # FLASHCARD DISPLAY
    # -----------------------------------------------------

    if st.session_state.flashcards:

        cards = (
            st.session_state.flashcards
        )

        total_cards = len(
            cards
        )


        # -------------------------------------------------
        # SAFETY CHECK
        # -------------------------------------------------

        if (
            st.session_state.flashcard_index
            >= total_cards
        ):

            st.session_state.flashcard_index = 0


        current_index = (
            st.session_state.flashcard_index
        )

        current_card = (
            cards[current_index]
        )


        front = current_card.get(
            "front",
            "Question unavailable"
        )

        back = current_card.get(
            "back",
            "Answer unavailable"
        )

        card_type = current_card.get(
            "type",
            "concept"
        )


        # -------------------------------------------------
        # HEADER
        # -------------------------------------------------

        header_col1, header_col2 = (
            st.columns([3, 1])
        )


        with header_col1:

            st.markdown(
                f"### 📚 {total_cards} Flashcards"
            )


        with header_col2:

            st.metric(
                "Current",
                f"{current_index + 1}/{total_cards}"
            )


        # -------------------------------------------------
        # PROGRESS
        # -------------------------------------------------

        progress = (
            (current_index + 1)
            / total_cards
        )

        st.progress(
            progress,
            text=(
                f"Card {current_index + 1} "
                f"of {total_cards}"
            )
        )

        st.divider()


        # -------------------------------------------------
        # QUESTION CARD
        # -------------------------------------------------

        st.markdown(
            f"""
<div class="flashcard-box">

<div class="flashcard-label">
🃏 FLASHCARD {current_index + 1}
</div>

<div class="flashcard-type">
{card_type}
</div>

<br><br>

<div class="flashcard-label">
QUESTION
</div>

<div class="flashcard-question">
{front}
</div>

</div>
""",
            unsafe_allow_html=True
        )


        # -------------------------------------------------
        # ANSWER
        # -------------------------------------------------

        if st.session_state.flashcard_show_answer:

            st.markdown(
                f"""
<div class="flashcard-box">

<div class="flashcard-label">
💡 ANSWER
</div>

<div class="flashcard-answer">
{back}
</div>

</div>
""",
                unsafe_allow_html=True
            )

        else:

            if st.button(
                "👁️ Show Answer",
                key=f"show_answer_{current_index}"
            ):

                st.session_state.flashcard_show_answer = True
                st.session_state.flashcards_reviewed += 1

                st.rerun()


        st.divider()


        # -------------------------------------------------
        # NAVIGATION
        # -------------------------------------------------

        nav1, nav2, nav3 = st.columns(3)


        with nav1:

            if st.button(
                "⬅️ Previous",
                key="flashcard_previous"
            ):

                st.session_state.flashcard_index = max(
                    0,
                    current_index - 1
                )

                st.session_state.flashcard_show_answer = False

                st.rerun()


        with nav2:

            if st.button(
                "🔀 Shuffle",
                key="flashcard_shuffle"
            ):

                shuffled_cards = (
                    cards.copy()
                )

                random.shuffle(
                    shuffled_cards
                )

                st.session_state.flashcards = (
                    shuffled_cards
                )

                st.session_state.flashcard_index = 0

                st.session_state.flashcard_show_answer = False

                st.rerun()


        with nav3:

            if st.button(
                "Next ➡️",
                key="flashcard_next"
            ):

                st.session_state.flashcard_index = min(
                    total_cards - 1,
                    current_index + 1
                )

                st.session_state.flashcard_show_answer = False

                st.rerun()


        st.divider()


        # -------------------------------------------------
        # DOWNLOAD FLASHCARDS
        # -------------------------------------------------

        download_data = json.dumps(
            cards,
            indent=2,
            ensure_ascii=False
        )

        st.download_button(
            label="📥 Download Flashcards",
            data=download_data,
            file_name="StudyBuddy_AI_Flashcards.json",
            mime="application/json",
            key="download_flashcards"
        )


        # -------------------------------------------------
        # FLASHCARD OVERVIEW
        # -------------------------------------------------

        st.divider()

        st.markdown(
            "### 📋 Flashcard Overview"
        )


        for i, card in enumerate(
            cards,
            start=1
        ):

            card_front = card.get(
                "front",
                "Question unavailable"
            )

            card_type_item = card.get(
                "type",
                "concept"
            )


            if i == current_index + 1:

                st.info(
                    f"🟣 **Card {i}** • "
                    f"{card_type_item} • "
                    f"{card_front}"
                )

            else:

                st.caption(
                    f"🃏 Card {i} • "
                    f"{card_type_item} • "
                    f"{card_front}"
                )


    elif st.session_state.flashcards == []:

        st.warning(
            "⚠️ Flashcards could not be generated. "
            "Please try again."
        )


    else:

        st.info(
            "👆 Select the number of cards and "
            "difficulty, then click "
            "**Generate Smart Flashcards**."
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
<div class="footer">

📚 <b>StudyBuddy AI</b>
• Learn smarter • Revise faster
• Powered by Gemini AI

</div>
""",
    unsafe_allow_html=True
)