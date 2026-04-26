import streamlit as st
from pypdf import PdfReader
from llm import LLMService
from agents.routing_agent import RoutingAgent
from rag.retrieval_agent import RetrievalAgent
from agents.explaining_agent import ExplainingAgent
from agents.quiz_agent import QuizAgent

st.set_page_config(
    page_title="Study Buddy",
    page_icon="📖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">

<style>
html, body,
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main,
.main .block-container {
    background-color: #F5F3EE !important;
    color: #1A1916 !important;
}

#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"] { display: none !important; }

.block-container {
    padding: 2.5rem 1.5rem 5rem !important;
    max-width: 760px !important;
}

html, body, p, div, span, label,
[class*="css"], .stMarkdown {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
h1, h2, h3 {
    font-family: 'Instrument Serif', serif !important;
    color: #1A1916 !important;
    letter-spacing: -0.01em;
}

.stButton > button {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    border-radius: 100px !important;
    padding: 10px 22px !important;
    border: 1.5px solid #1A1916 !important;
    background: #FFFFFF !important;
    color: #1A1916 !important;
    box-shadow: none !important;
    transition: all .18s ease !important;
}
.stButton > button:hover {
    background: #1A1916 !important;
    color: #FFFFFF !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }
.stButton > button:disabled {
    opacity: .35 !important;
    cursor: not-allowed !important;
    transform: none !important;
}

.btn-teal .stButton > button {
    background: #5DC8B0 !important;
    border-color: #5DC8B0 !important;
    color: #0D5C50 !important;
}
.btn-teal .stButton > button:hover {
    background: #3DB89A !important;
    border-color: #3DB89A !important;
    color: #fff !important;
}
.btn-dark .stButton > button {
    background: #1A1916 !important;
    border-color: #1A1916 !important;
    color: #FFFFFF !important;
}
.btn-dark .stButton > button:hover {
    background: #333 !important;
    border-color: #333 !important;
}
.btn-ghost .stButton > button {
    border-color: #E5E2DA !important;
    color: #9B9890 !important;
    background: transparent !important;
    font-size: 13px !important;
}
.btn-ghost .stButton > button:hover {
    background: #F0EDE8 !important;
    color: #1A1916 !important;
}

[data-testid="stFileUploader"] {
    border: 2px dashed #D5D2CA !important;
    border-radius: 14px !important;
    background: #FAFAF8 !important;
    padding: 1rem !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #5DC8B0 !important;
}

.stTextInput > div > div > input {
    border-radius: 100px !important;
    border: 1.5px solid #E5E2DA !important;
    padding: 10px 18px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 14px !important;
    background: #FAFAF8 !important;
    color: #1A1916 !important;
}
.stTextInput > div > div > input:focus {
    border-color: #5DC8B0 !important;
    box-shadow: 0 0 0 3px rgba(93,200,176,.15) !important;
}

[data-testid="stAlert"] {
    border-radius: 12px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

.stSpinner > div { color: #5DC8B0 !important; }

.card {
    background: #FFFFFF;
    border: 1px solid #E5E2DA;
    border-radius: 16px;
    padding: 24px 26px;
    margin-bottom: 16px;
    animation: fadeUp .3s ease both;
}
.hero-section { text-align: center; padding: 52px 0 36px; }
.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: #F0F0EB;
    color: #6B6960;
    font-size: 11px;
    font-weight: 600;
    padding: 5px 14px;
    border-radius: 100px;
    letter-spacing: .05em;
    text-transform: uppercase;
    margin-bottom: 18px;
}
.live-dot {
    width: 6px; height: 6px;
    background: #5DC8B0;
    border-radius: 50%;
    display: inline-block;
    animation: blink 1.4s ease-in-out infinite;
}
.hero-headline {
    font-family: 'Instrument Serif', serif;
    font-size: 48px;
    line-height: 1.1;
    color: #1A1916;
    margin-bottom: 14px;
}
.hero-headline em { color: #5DC8B0; font-style: italic; }
.hero-sub {
    font-size: 16px;
    color: #7A7870;
    line-height: 1.65;
    max-width: 420px;
    margin: 0 auto 36px;
}
.mode-card {
    background: #FFFFFF;
    border: 1.5px solid #E5E2DA;
    border-radius: 16px;
    padding: 22px 18px;
    text-align: center;
}
.mode-emoji { font-size: 28px; margin-bottom: 10px; }
.mode-title {
    font-family: 'Instrument Serif', serif;
    font-size: 18px;
    color: #1A1916;
    margin-bottom: 5px;
}
.mode-desc { font-size: 12.5px; color: #9B9890; line-height: 1.5; }

.agent-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #EFF9F7;
    color: #0D8A75;
    font-size: 11px;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 100px;
    letter-spacing: .05em;
    text-transform: uppercase;
    margin-bottom: 14px;
}
.progress-bar-wrap {
    height: 3px;
    background: #E5E2DA;
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 6px;
}
.progress-bar-fill {
    height: 100%;
    background: #5DC8B0;
    border-radius: 99px;
    transition: width .4s ease;
}
.lesson-text {
    font-size: 15px;
    line-height: 1.8;
    color: #4A4840;
    white-space: pre-wrap;
}
.answer-card {
    background: #EFF9F7;
    border: 1px solid #C5EDE4;
    border-radius: 14px;
    padding: 18px 20px;
    margin-top: 16px;
    animation: fadeUp .25s ease both;
}
.answer-who {
    font-size: 10.5px;
    font-weight: 700;
    color: #0D8A75;
    letter-spacing: .07em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.answer-text { font-size: 14.5px; color: #1C4A42; line-height: 1.75; }
.info-hint {
    background: #F0F0EB;
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 14px;
}
.info-hint-label {
    font-size: 10.5px;
    font-weight: 700;
    color: #9B9890;
    letter-spacing: .07em;
    text-transform: uppercase;
    margin-bottom: 5px;
}
.info-hint-text { font-size: 12.5px; color: #7A7870; line-height: 1.6; }
.divider { height: 1px; background: #E5E2DA; margin: 28px 0; }

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes blink {
    0%,100% { opacity: 1; }
    50%      { opacity: .25; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def split_sections(text):
    return [s.strip() for s in text.split("\n\n") if s.strip()]

def badge(label):
    st.markdown(
        f'<div class="agent-badge"><span class="live-dot"></span>{label}</div>',
        unsafe_allow_html=True,
    )

def progress_bar(current, total):
    pct = int((current / total) * 100) if total else 0
    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:space-between;'
        f'font-size:12px;color:#9B9890;margin-bottom:8px;">'
        f'<span>Section {current} of {total}</span><span>{pct}%</span></div>'
        f'<div class="progress-bar-wrap">'
        f'<div class="progress-bar-fill" style="width:{pct}%"></div></div>',
        unsafe_allow_html=True,
    )

def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
defaults = {
    "mode": None,
    "route": None,
    "page": "home",
    "document_ready": False,
    "document_text": "",
    "retrieved_chunks": [],
    "explanation": "",
    "lesson_sections": [],
    "current_section_index": 0,
    "last_answer": "",
    "other_query": "",
    "router_result": None,
    "quiz_data": None,
    "quiz_query": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "llm_service" not in st.session_state:
    st.session_state.llm_service = LLMService()
if "retrieval_agent" not in st.session_state:
    st.session_state.retrieval_agent = RetrievalAgent()
if "routing_agent" not in st.session_state:
    st.session_state.routing_agent = RoutingAgent(llm_service=st.session_state.llm_service)
if "explaining_agent" not in st.session_state:
    st.session_state.explaining_agent = ExplainingAgent(llm_service=st.session_state.llm_service)
if "quiz_agent" not in st.session_state:
    st.session_state.quiz_agent = QuizAgent(llm_service=st.session_state.llm_service)

# ─────────────────────────────────────────────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.page == "home":

    st.markdown("""
    <div class="hero-section">
        <div class="hero-eyebrow">
            <span class="live-dot"></span>Multi-agent AI tutor
        </div>
        <div class="hero-headline">Learn smarter,<br>not <em>harder.</em></div>
        <div class="hero-sub">
            Upload your lecture notes and let your AI study buddy do the heavy lifting.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown("""
        <div class="mode-card">
            <div class="mode-emoji">📚</div>
            <div class="mode-title">Study</div>
            <div class="mode-desc">Guided, section-by-section explanations from your own notes.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="btn-dark">', unsafe_allow_html=True)
        if st.button("Start Studying", use_container_width=True, key="btn_study"):
            st.session_state.mode = "study"
            st.session_state.route = st.session_state.routing_agent.route_mode("study")
            st.session_state.router_result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="mode-card">
            <div class="mode-emoji">🧠</div>
            <div class="mode-title">Practice</div>
            <div class="mode-desc">AI-generated quiz questions drawn from your own material.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="btn-ghost">', unsafe_allow_html=True)
        if st.button("Start Practicing", use_container_width=True, key="btn_practice"):
            st.session_state.mode = "practice"
            st.session_state.route = st.session_state.routing_agent.route_mode("practice")
            st.session_state.router_result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="mode-card">
            <div class="mode-emoji">✨</div>
            <div class="mode-title">Other</div>
            <div class="mode-desc">Ask for summaries, navigation, or custom help from the routing agent.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
        if st.button("Ask Study Buddy", use_container_width=True, key="btn_other"):
            st.session_state.mode = "other"
            st.session_state.route = st.session_state.routing_agent.route_mode("other")
            st.session_state.router_result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # STUDY / PRACTICE DOCUMENT FLOW
    if st.session_state.route in ("explaining", "quiz"):
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        is_study = st.session_state.route == "explaining"
        upload_key = "study_upload" if is_study else "quiz_upload"

        st.markdown('<div class="card">', unsafe_allow_html=True)
        badge("Routing Agent · " + ("Study" if is_study else "Practice") + " Mode")

        st.markdown(
            "<h3 style='font-size:22px;margin-bottom:4px;'>Upload your material</h3>"
            "<p style='font-size:13px;color:#7A7870;margin-bottom:20px;'>"
            "Drop in your lecture slides or notes — PDF only.</p>",
            unsafe_allow_html=True,
        )

        uploaded = st.file_uploader(
            "Choose a PDF",
            type="pdf",
            key=upload_key,
            label_visibility="collapsed",
        )

        if uploaded:
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
            prep = st.button("Prepare Document →", use_container_width=True, key="prep_btn")
            st.markdown('</div>', unsafe_allow_html=True)

            if prep:
                try:
                    with st.spinner("Reading and indexing your document…"):
                        text = extract_text_from_pdf(uploaded)
                        st.session_state.document_text = text
                        chunks = st.session_state.retrieval_agent.index_document(text)
                        st.session_state.document_ready = True

                    st.success(f"✓ Indexed {len(chunks)} sections — you're ready to go.")

                    if is_study:
                        st.session_state.page = "explaining"
                        st.session_state.explanation = ""
                        st.session_state.retrieved_chunks = []
                        st.session_state.lesson_sections = []
                        st.session_state.current_section_index = 0
                        st.session_state.last_answer = ""
                        st.rerun()
                    else:
                        st.session_state.page = "quiz"
                        st.session_state.quiz_data = None
                        st.session_state.quiz_query = "Create a practice quiz from this lecture."
                        st.rerun()
                except Exception as exc:
                    st.session_state.document_ready = False
                    st.error(f"Document preparation failed: {exc}")

        st.markdown("""
        <div class="info-hint">
            <div class="info-hint-label">How it works</div>
            <div class="info-hint-text">
                Your PDF is parsed, chunked, and stored in a vector database.
                The Retrieval Agent searches it during every lesson and quiz.
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # OTHER FLOW
    elif st.session_state.route == "other":
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        badge("Routing Agent · Other Request")

        st.markdown(
            "<h3 style='font-size:22px;margin-bottom:4px;'>Tell Study Buddy what you need</h3>"
            "<p style='font-size:13px;color:#7A7870;margin-bottom:20px;'>"
            "You can ask for an explanation, summary, quiz, or help moving through the lesson.</p>",
            unsafe_allow_html=True,
        )

        other_query = st.text_input(
            "Other Request",
            value=st.session_state.other_query,
            placeholder="e.g. Explain RLHF more simply, summarize this lecture, or quiz me on reward models",
            label_visibility="collapsed",
            key="other_input"
        )

        st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
        submit_other = st.button("Submit Request →", use_container_width=True, key="submit_other")
        st.markdown('</div>', unsafe_allow_html=True)

        if submit_other and other_query.strip():
            st.session_state.other_query = other_query

            doc_context = {
                "summary_preview": st.session_state.document_text[:1000] if st.session_state.document_text else "",
                "candidate_headings": []
            }

            app_state = {
                "current_section": st.session_state.current_section_index,
                "mode": "general"
            }

            with st.spinner("Routing your request…"):
                routing_result = st.session_state.routing_agent.llm_router_decision(
                    user_query=other_query,
                    has_document=bool(st.session_state.document_text),
                    doc_context=doc_context,
                    app_state=app_state
                )

            st.session_state.router_result = routing_result

        if st.session_state.router_result:
            result = st.session_state.router_result
            selected_agent = result.get("selected_agent", "clarification_agent")

            st.markdown(
                f"""
                <div class="info-hint">
                    <div class="info-hint-label">Routing Decision</div>
                    <div class="info-hint-text">
                        Selected agent: <strong>{selected_agent}</strong><br>
                        Intent: <strong>{result.get("intent", "unknown")}</strong><br>
                        Confidence: <strong>{result.get("confidence", 0.0)}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if selected_agent == "explaining_agent":
                if st.session_state.document_text:
                    try:
                        retrieved_chunks = st.session_state.retrieval_agent.retrieve(st.session_state.other_query, top_k=5)
                        st.session_state.retrieved_chunks = retrieved_chunks

                        with st.spinner("Preparing explanation…"):
                            answer = st.session_state.explaining_agent.answer_followup(
                                st.session_state.other_query,
                                retrieved_chunks
                            )

                        st.session_state.last_answer = answer

                        st.markdown(
                            f'<div class="answer-card">'
                            f'<div class="answer-who"><span class="live-dot"></span>&nbsp;Explaining Agent</div>'
                            f'<div class="answer-text">{st.session_state.last_answer}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    except Exception as exc:
                        st.error(f"Explanation failed: {exc}")
                else:
                    st.warning("Please upload a document first so I can explain from your lecture materials.")

            elif selected_agent == "quiz_agent":
                if st.session_state.document_text:
                    try:
                        retrieved_chunks = st.session_state.retrieval_agent.retrieve(st.session_state.other_query, top_k=5)
                        st.session_state.retrieved_chunks = retrieved_chunks

                        with st.spinner("Preparing quiz…"):
                            st.session_state.quiz_data = st.session_state.quiz_agent.generate_quiz(retrieved_chunks)

                        quiz_title = st.session_state.quiz_data.get("title", "Quick Quiz")
                        st.markdown(
                            f'<div class="answer-card">'
                            f'<div class="answer-who"><span class="live-dot"></span>&nbsp;Quiz Agent</div>'
                            f'<div class="answer-text">{quiz_title} is ready below.</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                        for idx, question in enumerate(st.session_state.quiz_data.get("questions", []), start=1):
                            st.markdown(f"**Question {idx}.** {question.get('question', '')}")
                            options = question.get("options", [])
                            if options:
                                for option in options:
                                    st.write(f"- {option}")
                            st.caption(f"Answer: {question.get('answer', '')}")
                            st.caption(f"Why: {question.get('explanation', '')}")
                    except Exception as exc:
                        st.error(f"Quiz generation failed: {exc}")
                else:
                    st.warning("Please upload a document first so I can generate a quiz from your lecture materials.")

            elif selected_agent == "navigation_agent":
                st.info("Navigation Agent selected. This can move you to the next or previous lesson section.")

            elif selected_agent == "retrieval_agent":
                st.info("Retrieval Agent selected. Upload a relevant document first if needed.")

            elif selected_agent == "query_enhancer":
                st.info("Query Enhancement Agent selected. This can rewrite your question before retrieval.")

            elif selected_agent == "clarification_agent":
                clarification_question = result.get("clarification_question")
                if clarification_question:
                    st.warning(clarification_question)
                else:
                    st.warning("Could you clarify what you would like to do?")

        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# EXPLAINING PAGE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "explaining":

    st.markdown('<div class="btn-ghost">', unsafe_allow_html=True)
    if st.button("← Back to home", key="back_btn"):
        st.session_state.page = "home"
        st.session_state.explanation = ""
        st.session_state.retrieved_chunks = []
        st.session_state.lesson_sections = []
        st.session_state.current_section_index = 0
        st.session_state.last_answer = ""
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding:20px 0 8px;">
        <h1 style="font-size:38px;margin:0 0 6px;">Today's Lesson</h1>
        <p style="font-size:14px;color:#7A7870;margin:0;">
            Work through each section at your own pace, then ask anything.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.explanation:
        try:
            with st.spinner("Retrieving content and preparing your lesson…"):
                chunks = st.session_state.retrieval_agent.retrieve(
                    "main topic of the lecture", top_k=5
                )
                st.session_state.retrieved_chunks = chunks
                explanation = st.session_state.explaining_agent.generate_full_lesson(chunks)
                st.session_state.explanation = explanation
                st.session_state.lesson_sections = split_sections(explanation)
                st.session_state.current_section_index = 0
        except Exception as exc:
            st.error(f"Lesson generation failed: {exc}")

    if st.session_state.lesson_sections:
        idx = st.session_state.current_section_index
        total = len(st.session_state.lesson_sections)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        badge("Explaining Agent · Active")
        progress_bar(idx + 1, total)

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        st.markdown(
            f'<div class="lesson-text">{st.session_state.lesson_sections[idx]}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        nav_l, nav_r = st.columns(2, gap="small")
        with nav_l:
            st.markdown('<div class="btn-ghost">', unsafe_allow_html=True)
            if st.button("← Previous", disabled=(idx == 0), use_container_width=True, key="prev"):
                st.session_state.current_section_index -= 1
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        with nav_r:
            if idx < total - 1:
                st.markdown('<div class="btn-dark">', unsafe_allow_html=True)
                if st.button("Next →", use_container_width=True, key="next"):
                    st.session_state.current_section_index += 1
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
                st.button("✓ Lesson Complete", use_container_width=True, disabled=True, key="done")
                st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    badge("Explaining Agent · Ask Anything")

    st.markdown(
        "<h3 style='font-size:20px;margin:0 0 4px;'>Have a question?</h3>"
        "<p style='font-size:13px;color:#7A7870;margin:0 0 16px;'>"
        "Ask anything about the material — your agent will find the answer.</p>",
        unsafe_allow_html=True,
    )

    followup = st.text_input(
        "Ask",
        placeholder="e.g. Can you explain this more simply?",
        key="followup_input",
        label_visibility="collapsed",
    )

    st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
    ask = st.button("Ask →", use_container_width=True, key="ask_btn")
    st.markdown('</div>', unsafe_allow_html=True)

    if ask and followup.strip():
        try:
            with st.spinner("Thinking…"):
                answer = st.session_state.explaining_agent.answer_followup(
                    followup, st.session_state.retrieved_chunks
                )
            st.session_state.last_answer = answer
        except Exception as exc:
            st.error(f"Follow-up answer failed: {exc}")

    if st.session_state.last_answer:
        st.markdown(
            f'<div class="answer-card">'
            f'<div class="answer-who"><span class="live-dot"></span>&nbsp;Explaining Agent</div>'
            f'<div class="answer-text">{st.session_state.last_answer}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# QUIZ PAGE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "quiz":

    st.markdown('<div class="btn-ghost">', unsafe_allow_html=True)
    if st.button("← Back to home", key="quiz_back_btn"):
        st.session_state.page = "home"
        st.session_state.quiz_data = None
        st.session_state.quiz_query = ""
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding:20px 0 8px;">
        <h1 style="font-size:38px;margin:0 0 6px;">Practice Quiz</h1>
        <p style="font-size:14px;color:#7A7870;margin:0;">
            Test yourself on the key ideas from your uploaded material.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    badge("Quiz Agent · Active")

    quiz_prompt = st.text_input(
        "Quiz topic",
        value=st.session_state.quiz_query or "Create a practice quiz from this lecture.",
        placeholder="e.g. Focus on the main concepts and definitions",
        label_visibility="collapsed",
        key="quiz_prompt_input",
    )

    st.markdown('<div class="btn-teal">', unsafe_allow_html=True)
    generate_quiz = st.button("Generate Quiz →", use_container_width=True, key="generate_quiz_btn")
    st.markdown('</div>', unsafe_allow_html=True)

    if generate_quiz and quiz_prompt.strip():
        st.session_state.quiz_query = quiz_prompt
        try:
            with st.spinner("Retrieving content and writing your quiz…"):
                quiz_chunks = st.session_state.retrieval_agent.retrieve(quiz_prompt, top_k=5)
                st.session_state.retrieved_chunks = quiz_chunks
                st.session_state.quiz_data = st.session_state.quiz_agent.generate_quiz(quiz_chunks)
        except Exception as exc:
            st.error(f"Quiz generation failed: {exc}")

    quiz_data = st.session_state.quiz_data
    if quiz_data:
        st.markdown(f"### {quiz_data.get('title', 'Practice Quiz')}")
        for idx, question in enumerate(quiz_data.get("questions", []), start=1):
            st.markdown(f"**Question {idx}.** {question.get('question', '')}")
            if question.get("type") == "multiple_choice":
                st.radio(
                    "Choose one",
                    question.get("options", []),
                    key=f"quiz_question_{idx}",
                    label_visibility="collapsed",
                )
            else:
                st.text_input(
                    "Your answer",
                    key=f"quiz_short_answer_{idx}",
                    label_visibility="collapsed",
                    placeholder="Type your answer here",
                )

            with st.expander("Show answer"):
                st.write(question.get("answer", ""))
                explanation = question.get("explanation")
                if explanation:
                    st.caption(explanation)
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
