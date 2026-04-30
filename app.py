import streamlit as st
from pypdf import PdfReader
from llm import LLMService
from agents.routing_agent import RoutingAgent
from rag.retrieval_agent import RetrievalAgent
from agents.explaining_agent import ExplainingAgent
from agents.quiz_agent import QuizAgent
from agents.query_enhancer_agent import QueryEnhancerAgent
from agents.response_review_agent import ResponseReviewAgent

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
.quiz-answer {
    background: #FAFAF8;
    border: 1px solid #E5E2DA;
    border-radius: 14px;
    padding: 14px 16px;
    margin: 10px 0 20px;
}
.quiz-answer-label {
    font-size: 10.5px;
    font-weight: 700;
    color: #9B9890;
    letter-spacing: .07em;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.quiz-answer-text {
    font-size: 14px;
    color: #4A4840;
    line-height: 1.7;
}
.quiz-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin: 12px 0 18px;
    flex-wrap: wrap;
}
.quiz-intro {
    font-size: 13px;
    color: #7A7870;
    margin: 0;
}
.quiz-feedback {
    border-radius: 14px;
    padding: 14px 16px;
    margin: 12px 0 20px;
}
.quiz-feedback.correct {
    background: #EFF9F7;
    border: 1px solid #C5EDE4;
}
.quiz-feedback.incorrect {
    background: #FFF5F2;
    border: 1px solid #F3D1C6;
}
.quiz-feedback-title {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: .07em;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.quiz-feedback.correct .quiz-feedback-title,
.quiz-feedback.correct .quiz-answer-text {
    color: #1C4A42;
}
.quiz-feedback.incorrect .quiz-feedback-title,
.quiz-feedback.incorrect .quiz-answer-text {
    color: #7B3B2C;
}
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


def activate_document(doc_name):
    document = st.session_state.document_library.get(doc_name)
    if not document:
        raise ValueError(f"Document '{doc_name}' is not available in this session.")

    st.session_state.document_text = document["text"]
    st.session_state.document_ready = True
    st.session_state.active_document_name = doc_name
    st.session_state.retrieval_agent.index_document(document["text"])


def save_uploaded_document(uploaded_file):
    text = extract_text_from_pdf(uploaded_file)
    chunks = st.session_state.retrieval_agent.index_document(text)
    st.session_state.document_text = text
    st.session_state.document_ready = True
    st.session_state.active_document_name = uploaded_file.name
    st.session_state.document_library[uploaded_file.name] = {
        "text": text,
        "section_count": len(chunks),
    }
    return chunks


def reset_learning_views():
    st.session_state.explanation = ""
    st.session_state.retrieved_chunks = []
    st.session_state.lesson_sections = []
    st.session_state.current_section_index = 0
    st.session_state.last_answer = ""
    st.session_state.last_enhanced_query = None
    st.session_state.last_review_notes = ""
    st.session_state.quiz_data = None
    st.session_state.quiz_query = ""
    st.session_state.revealed_answers = {}
    st.session_state.quiz_feedback = {}


def enhance_query(user_query, intent="general"):
    preview = st.session_state.document_text[:1200] if st.session_state.document_text else ""
    enhancement = st.session_state.query_enhancer_agent.enhance_query(
        user_query=user_query,
        document_preview=preview,
        intent=intent,
    )
    st.session_state.last_enhanced_query = enhancement
    return enhancement


def review_explanation(user_query, draft_response, retrieved_chunks):
    review = st.session_state.response_review_agent.review_explanation(
        user_query=user_query,
        draft_response=draft_response,
        retrieved_chunks=retrieved_chunks,
    )
    st.session_state.last_review_notes = review.get("notes", "")
    return review.get("final_response", draft_response)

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
    "last_enhanced_query": None,
    "last_review_notes": "",
    "other_query": "",
    "router_result": None,
    "quiz_data": None,
    "quiz_query": "",
    "revealed_answers": {},
    "document_library": {},
    "active_document_name": None,
    "quiz_feedback": {},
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
if "query_enhancer_agent" not in st.session_state:
    st.session_state.query_enhancer_agent = QueryEnhancerAgent(llm_service=st.session_state.llm_service)
if "response_review_agent" not in st.session_state:
    st.session_state.response_review_agent = ResponseReviewAgent(llm_service=st.session_state.llm_service)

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
        if st.button("Start Studying", use_container_width=True, key="btn_study"):
            st.session_state.mode = "study"
            st.session_state.route = st.session_state.routing_agent.route_mode("study")
            st.session_state.router_result = None
            st.rerun()

    with col2:
        st.markdown("""
        <div class="mode-card">
            <div class="mode-emoji">🧠</div>
            <div class="mode-title">Practice</div>
            <div class="mode-desc">AI-generated quiz questions drawn from your own material.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        if st.button("Start Practicing", use_container_width=True, key="btn_practice"):
            st.session_state.mode = "practice"
            st.session_state.route = st.session_state.routing_agent.route_mode("practice")
            st.session_state.router_result = None
            st.rerun()

    with col3:
        st.markdown("""
        <div class="mode-card">
            <div class="mode-emoji">✨</div>
            <div class="mode-title">Other</div>
            <div class="mode-desc">Ask for summaries, navigation, or custom help from the routing agent.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        if st.button("Ask Study Buddy", use_container_width=True, key="btn_other"):
            st.session_state.mode = "other"
            st.session_state.route = st.session_state.routing_agent.route_mode("other")
            st.session_state.router_result = None
            st.rerun()

    if st.session_state.document_library:
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        badge("Session Files · Available")
        st.markdown(
            "<h3 style='font-size:22px;margin-bottom:4px;'>Files in this session</h3>"
            "<p style='font-size:13px;color:#7A7870;margin-bottom:16px;'>"
            "These uploads stay available while the app is open. You can switch between them without re-uploading.</p>",
            unsafe_allow_html=True,
        )

        doc_options = list(st.session_state.document_library.keys())
        default_index = 0
        if st.session_state.active_document_name in doc_options:
            default_index = doc_options.index(st.session_state.active_document_name)

        selected_session_doc = st.selectbox(
            "Available session files",
            doc_options,
            index=default_index,
            key="session_doc_selector",
        )

        selected_doc_meta = st.session_state.document_library[selected_session_doc]
        active_label = "Yes" if selected_session_doc == st.session_state.active_document_name else "No"
        st.caption(
            f"Sections indexed: {selected_doc_meta['section_count']} • Active now: {active_label}"
        )

        if st.button("Use This File", use_container_width=True, key="use_session_doc_btn"):
            try:
                activate_document(selected_session_doc)
                reset_learning_views()
                st.success(f"{selected_session_doc} is now the active file.")
            except Exception as exc:
                st.error(f"Could not activate file: {exc}")

    # STUDY / PRACTICE DOCUMENT FLOW
    if st.session_state.route in ("explaining", "quiz"):
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        is_study = st.session_state.route == "explaining"
        upload_key = "study_upload" if is_study else "quiz_upload"

        upload_container = st.container()
        with upload_container:
            badge("Routing Agent · " + ("Study" if is_study else "Practice") + " Mode")

            st.markdown(
                "<h3 style='font-size:22px;margin-bottom:4px;'>Upload your material</h3>"
                "<p style='font-size:13px;color:#7A7870;margin-bottom:20px;'>"
                "Drop in your lecture slides or notes — PDF only, or reuse a file from this session.</p>",
                unsafe_allow_html=True,
            )

            existing_docs = list(st.session_state.document_library.keys())
            if existing_docs:
                selected_existing_doc = st.selectbox(
                    "Reuse an uploaded file",
                    existing_docs,
                    index=existing_docs.index(st.session_state.active_document_name)
                    if st.session_state.active_document_name in existing_docs else 0,
                    key=f"existing_doc_{upload_key}",
                )

                if st.button("Use Selected File →", use_container_width=True, key=f"use_existing_{upload_key}"):
                    try:
                        with st.spinner("Loading your saved session document…"):
                            activate_document(selected_existing_doc)
                            reset_learning_views()

                        if is_study:
                            st.session_state.page = "explaining"
                        else:
                            st.session_state.page = "quiz"
                            st.session_state.quiz_query = "Create a practice quiz from this lecture."
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not reuse file: {exc}")

                st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

            uploaded = st.file_uploader(
                "Choose a PDF",
                type="pdf",
                key=upload_key,
                label_visibility="collapsed",
            )

            if uploaded:
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
                prep = st.button("Prepare Document →", use_container_width=True, key="prep_btn")

                if prep:
                    try:
                        with st.spinner("Reading and indexing your document…"):
                            chunks = save_uploaded_document(uploaded)
                            reset_learning_views()

                        st.success(f"✓ Indexed {len(chunks)} sections from {uploaded.name} — you're ready to go.")

                        if is_study:
                            st.session_state.page = "explaining"
                            st.rerun()
                        else:
                            st.session_state.page = "quiz"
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

    # OTHER FLOW
    elif st.session_state.route == "other":
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        other_container = st.container()
        with other_container:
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

            submit_other = st.button("Submit Request →", use_container_width=True, key="submit_other")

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

            if st.session_state.active_document_name:
                st.caption(f"Active file: {st.session_state.active_document_name}")

            if selected_agent == "explaining_agent":
                if st.session_state.document_text:
                    try:
                        enhancement = enhance_query(st.session_state.other_query, intent="explain")
                        retrieved_chunks = st.session_state.retrieval_agent.retrieve(
                            enhancement["retrieval_query"],
                            top_k=5,
                        )
                        st.session_state.retrieved_chunks = retrieved_chunks

                        with st.spinner("Preparing explanation…"):
                            draft_answer = st.session_state.explaining_agent.answer_followup(
                                enhancement["enhanced_query"],
                                retrieved_chunks
                            )
                            answer = review_explanation(
                                enhancement["enhanced_query"],
                                draft_answer,
                                retrieved_chunks,
                            )

                        st.session_state.last_answer = answer
                        st.caption(
                            f"Query Enhancer used: {enhancement['retrieval_query']}"
                        )
                        if st.session_state.last_review_notes:
                            st.caption(f"Response Review Agent: {st.session_state.last_review_notes}")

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
                        enhancement = enhance_query(st.session_state.other_query, intent="quiz")
                        retrieved_chunks = st.session_state.retrieval_agent.retrieve(
                            enhancement["retrieval_query"],
                            top_k=5,
                        )
                        st.session_state.retrieved_chunks = retrieved_chunks

                        with st.spinner("Preparing quiz…"):
                            st.session_state.quiz_data = st.session_state.quiz_agent.generate_quiz(retrieved_chunks)

                        st.caption(
                            f"Query Enhancer used: {enhancement['retrieval_query']}"
                        )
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
                if st.session_state.document_text:
                    try:
                        enhancement = enhance_query(st.session_state.other_query, intent="retrieve")
                        retrieved_chunks = st.session_state.retrieval_agent.retrieve(
                            enhancement["retrieval_query"],
                            top_k=5,
                        )
                        st.session_state.retrieved_chunks = retrieved_chunks
                        st.caption(
                            f"Query Enhancer used: {enhancement['retrieval_query']}"
                        )
                        st.markdown("### Retrieved lecture snippets")
                        for idx, chunk in enumerate(retrieved_chunks, start=1):
                            st.markdown(f"**Snippet {idx}.** {chunk}")
                    except Exception as exc:
                        st.error(f"Retrieval failed: {exc}")
                else:
                    st.warning("Please upload a document first so I can retrieve relevant lecture sections.")

            elif selected_agent == "query_enhancer":
                if st.session_state.document_text:
                    try:
                        enhancement = enhance_query(st.session_state.other_query, intent="explain")
                        if enhancement.get("needs_clarification"):
                            st.warning(
                                enhancement.get("clarification_question")
                                or "Please tell me which lecture idea you want to focus on."
                            )
                        else:
                            retrieved_chunks = st.session_state.retrieval_agent.retrieve(
                                enhancement["retrieval_query"],
                                top_k=5,
                            )
                            st.session_state.retrieved_chunks = retrieved_chunks
                            with st.spinner("Rewriting your request and preparing an explanation…"):
                                draft_answer = st.session_state.explaining_agent.answer_followup(
                                    enhancement["enhanced_query"],
                                    retrieved_chunks,
                                )
                                reviewed_answer = review_explanation(
                                    enhancement["enhanced_query"],
                                    draft_answer,
                                    retrieved_chunks,
                                )

                            st.session_state.last_answer = reviewed_answer
                            st.caption(f"Original request: {st.session_state.other_query}")
                            st.caption(f"Enhanced request: {enhancement['enhanced_query']}")
                            st.caption(f"Retrieval query: {enhancement['retrieval_query']}")
                            if st.session_state.last_review_notes:
                                st.caption(f"Response Review Agent: {st.session_state.last_review_notes}")
                            st.markdown(
                                f'<div class="answer-card">'
                                f'<div class="answer-who"><span class="live-dot"></span>&nbsp;Explaining Agent</div>'
                                f'<div class="answer-text">{st.session_state.last_answer}</div>'
                                f'</div>',
                                unsafe_allow_html=True,
                            )
                    except Exception as exc:
                        st.error(f"Query enhancement flow failed: {exc}")
                else:
                    st.warning("Please upload a document first so I can improve your request against your lecture.")

            elif selected_agent == "clarification_agent":
                clarification_question = result.get("clarification_question")
                if clarification_question:
                    st.warning(clarification_question)
                else:
                    st.warning("Could you clarify what you would like to do?")


# ─────────────────────────────────────────────────────────────────────────────
# EXPLAINING PAGE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "explaining":

    if st.button("← Back to home", key="back_btn"):
        st.session_state.page = "home"
        st.session_state.explanation = ""
        st.session_state.retrieved_chunks = []
        st.session_state.lesson_sections = []
        st.session_state.current_section_index = 0
        st.session_state.last_answer = ""
        st.rerun()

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
                draft_explanation = st.session_state.explaining_agent.generate_full_lesson(chunks)
                explanation = review_explanation(
                    "Teach the main topic of the lecture.",
                    draft_explanation,
                    chunks,
                )
                st.session_state.explanation = explanation
                st.session_state.lesson_sections = split_sections(explanation)
                st.session_state.current_section_index = 0
        except Exception as exc:
            st.error(f"Lesson generation failed: {exc}")

    if st.session_state.lesson_sections:
        idx = st.session_state.current_section_index
        total = len(st.session_state.lesson_sections)

        lesson_container = st.container()
        with lesson_container:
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
                if st.button("← Previous", disabled=(idx == 0), use_container_width=True, key="prev"):
                    st.session_state.current_section_index -= 1
                    st.rerun()

            with nav_r:
                if idx < total - 1:
                    if st.button("Next →", use_container_width=True, key="next"):
                        st.session_state.current_section_index += 1
                        st.rerun()
                else:
                    st.button("✓ Lesson Complete", use_container_width=True, disabled=True, key="done")

    ask_container = st.container()
    with ask_container:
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

        ask = st.button("Ask →", use_container_width=True, key="ask_btn")

    if ask and followup.strip():
        try:
            with st.spinner("Thinking…"):
                enhancement = enhance_query(followup, intent="explain")
                if enhancement.get("retrieval_query"):
                    followup_chunks = st.session_state.retrieval_agent.retrieve(
                        enhancement["retrieval_query"],
                        top_k=5,
                    )
                else:
                    followup_chunks = st.session_state.retrieved_chunks
                st.session_state.retrieved_chunks = followup_chunks
                draft_answer = st.session_state.explaining_agent.answer_followup(
                    enhancement["enhanced_query"],
                    followup_chunks
                )
                answer = review_explanation(
                    enhancement["enhanced_query"],
                    draft_answer,
                    followup_chunks,
                )
            st.session_state.last_answer = answer
        except Exception as exc:
            st.error(f"Follow-up answer failed: {exc}")

    if st.session_state.last_answer:
        if st.session_state.last_enhanced_query:
            st.caption(
                f"Query Enhancer used: {st.session_state.last_enhanced_query.get('retrieval_query', '')}"
            )
        if st.session_state.last_review_notes:
            st.caption(f"Response Review Agent: {st.session_state.last_review_notes}")
        st.markdown(
            f'<div class="answer-card">'
            f'<div class="answer-who"><span class="live-dot"></span>&nbsp;Explaining Agent</div>'
            f'<div class="answer-text">{st.session_state.last_answer}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────────────────────
# QUIZ PAGE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "quiz":

    top_l, top_r = st.columns([1, 3], gap="small")
    with top_l:
        st.markdown('<div class="btn-ghost">', unsafe_allow_html=True)
        if st.button("← Back to home", key="quiz_back_btn"):
            st.session_state.page = "home"
            st.session_state.quiz_data = None
            st.session_state.quiz_query = ""
            st.session_state.revealed_answers = {}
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

    badge("Quiz Agent · Active")
    st.markdown(
        """
        <div class="quiz-toolbar">
            <p class="quiz-intro">Choose a focus area or generate a mixed quiz from the full lecture.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
                enhancement = enhance_query(quiz_prompt, intent="quiz")
                quiz_chunks = st.session_state.retrieval_agent.retrieve(
                    enhancement["retrieval_query"],
                    top_k=5,
                )
                st.session_state.retrieved_chunks = quiz_chunks
                st.session_state.quiz_data = st.session_state.quiz_agent.generate_quiz(quiz_chunks)
                st.session_state.revealed_answers = {}
                st.session_state.quiz_feedback = {}
        except Exception as exc:
            st.error(f"Quiz generation failed: {exc}")

    quiz_data = st.session_state.quiz_data
    if quiz_data:
        if st.session_state.last_enhanced_query:
            st.caption(
                f"Query Enhancer used: {st.session_state.last_enhanced_query.get('retrieval_query', '')}"
            )
        st.markdown(f"### {quiz_data.get('title', 'Practice Quiz')}")
        total_questions = len(quiz_data.get("questions", []))
        graded_feedback = [
            value for value in st.session_state.quiz_feedback.values()
            if isinstance(value, dict) and "score" in value
        ]
        if graded_feedback:
            score_total = sum(item.get("score", 0.0) for item in graded_feedback)
            st.caption(f"Current score: {score_total:.1f} / {total_questions}")

        for idx, question in enumerate(quiz_data.get("questions", []), start=1):
            question_key = f"quiz_question_{idx}"
            short_answer_key = f"quiz_short_answer_{idx}"
            feedback_key = f"quiz_feedback_{idx}"

            st.markdown(f"**Question {idx}.** {question.get('question', '')}")
            if question.get("type") == "multiple_choice":
                st.radio(
                    "Choose one",
                    question.get("options", []),
                    key=question_key,
                    label_visibility="collapsed",
                    index=None,
                )
            else:
                st.text_input(
                    "Your answer",
                    key=short_answer_key,
                    label_visibility="collapsed",
                    placeholder="Type your answer here",
                )

            if st.button("Check answer", key=f"check_answer_{idx}"):
                try:
                    student_answer = (
                        st.session_state.get(question_key)
                        if question.get("type") == "multiple_choice"
                        else st.session_state.get(short_answer_key)
                    )
                    st.session_state.quiz_feedback[feedback_key] = (
                        st.session_state.quiz_agent.check_answer(question, student_answer)
                    )
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not check answer: {exc}")

            feedback = st.session_state.quiz_feedback.get(feedback_key)
            if feedback:
                feedback_class = "correct" if feedback.get("is_correct") else "incorrect"
                feedback_title = "Correct" if feedback.get("is_correct") else "Needs review"
                feedback_html = f"""
                <div class="quiz-feedback {feedback_class}">
                    <div class="quiz-feedback-title">{feedback_title}</div>
                    <div class="quiz-answer-text">{feedback.get("feedback", "")}</div>
                """
                if not feedback.get("is_correct"):
                    feedback_html += (
                        f'<div class="quiz-answer-label" style="margin-top:12px;">Correct answer</div>'
                        f'<div class="quiz-answer-text">{feedback.get("correct_answer", "")}</div>'
                    )
                explanation = feedback.get("explanation")
                if explanation:
                    feedback_html += (
                        f'<div class="quiz-answer-label" style="margin-top:12px;">Why</div>'
                        f'<div class="quiz-answer-text">{explanation}</div>'
                    )
                feedback_html += "</div>"
                st.markdown(feedback_html, unsafe_allow_html=True)

            answer_key = f"quiz_answer_{idx}"
            is_revealed = st.session_state.revealed_answers.get(answer_key, False)

            answer_label = "Hide answer" if is_revealed else "Show answer"
            if st.button(answer_label, key=f"toggle_answer_{idx}"):
                st.session_state.revealed_answers[answer_key] = not is_revealed
                st.rerun()

            if st.session_state.revealed_answers.get(answer_key, False):
                explanation = question.get("explanation")
                answer_html = f"""
                <div class="quiz-answer">
                    <div class="quiz-answer-label">Answer</div>
                    <div class="quiz-answer-text">{question.get("answer", "")}</div>
                """
                if explanation:
                    answer_html += (
                        f'<div class="quiz-answer-label" style="margin-top:12px;">Why</div>'
                        f'<div class="quiz-answer-text">{explanation}</div>'
                    )
                answer_html += "</div>"
                st.markdown(answer_html, unsafe_allow_html=True)
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
