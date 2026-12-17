import streamlit as st
import pymupdf
import chromadb
import ollama
import hashlib
import ast
import operator
import html

st.set_page_config(
    page_title="Study Universe | College Notes",
    page_icon="🎬",
    layout="wide"
)

LLM_MODEL = "llama3.1"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(path="./chroma_db")

# -------------------- CSS --------------------

try:
    css = open("style.css", encoding="utf-8").read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
except Exception:
    pass

st.markdown("""
<style>
.hero {
    position: relative;
    padding: 55px 42px;
    border-radius: 22px;
    overflow: hidden;
    background:
        linear-gradient(90deg, #080808 5%, rgba(15,15,15,.93) 48%, rgba(15,15,15,.25)),
        radial-gradient(circle at 80% 20%, #690009, #181818 60%);
    border: 1px solid #343434;
    box-shadow: 0 15px 45px rgba(0,0,0,.45);
    margin-bottom: 30px;
}
.hero-tag {
    color: #e50914;
    font-weight: 900;
    letter-spacing: 4px;
    font-size: 13px;
}
.hero-title {
    color: white;
    font-size: clamp(35px, 5vw, 58px);
    font-weight: 900;
    line-height: 1.1;
    margin-top: 14px;
    letter-spacing: -2px;
}
.hero-description {
    color: #d0d0d0;
    font-size: 16px;
    max-width: 580px;
    line-height: 1.8;
    margin-top: 18px;
}
.hero-stat {
    display: inline-block;
    background: rgba(229,9,20,.15);
    border: 1px solid rgba(229,9,20,.4);
    color: white;
    border-radius: 9px;
    padding: 8px 13px;
    margin-top: 18px;
    font-size: 13px;
    font-weight: 700;
}
.section-title {
    color: white;
    font-size: 25px;
    font-weight: 800;
    margin: 28px 0 5px 0;
}
.section-subtitle {
    color: #999;
    font-size: 13px;
    margin-bottom: 18px;
}
.subject-card {
    background: linear-gradient(145deg, #262626, #171717);
    border: 1px solid #353535;
    border-radius: 15px;
    padding: 20px 16px;
    min-height: 130px;
    transition: .25s ease;
}
.subject-card:hover {
    transform: translateY(-4px);
    border-color: #e50914;
    box-shadow: 0 8px 25px rgba(229,9,20,.15);
}
.subject-icon {
    font-size: 28px;
    margin-bottom: 12px;
}
.subject-name {
    color: white;
    font-weight: 800;
    font-size: 15px;
}
.subject-desc {
    color: #999;
    font-size: 12px;
    margin-top: 5px;
}
.learning-card {
    background: linear-gradient(135deg, #252525, #151515);
    border: 1px solid #343434;
    border-radius: 16px;
    padding: 20px;
}
.learning-label {
    color: #e50914;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 900;
}
.learning-title {
    color: white;
    font-size: 19px;
    font-weight: 800;
    margin-top: 10px;
}
.learning-desc {
    color: #aaa;
    font-size: 13px;
    line-height: 1.7;
}
.recent-card {
    background: #1c1c1c;
    border: 1px solid #303030;
    border-radius: 12px;
    padding: 14px;
    color: white;
    overflow-wrap: anywhere;
}
.suggest-card {
    background: linear-gradient(135deg, #242424, #171717);
    border: 1px solid #333;
    border-radius: 13px;
    padding: 15px;
    min-height: 95px;
}
</style>
""", unsafe_allow_html=True)


# -------------------- SESSION STATE --------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "recent_pdfs" not in st.session_state:
    st.session_state.recent_pdfs = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "file_hash" not in st.session_state:
    st.session_state.file_hash = None


# -------------------- CALCULATOR --------------------

def safe_calculate(expression):
    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed:
            return allowed[type(node.op)](
                evaluate(node.left), evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
            return allowed[type(node.op)](evaluate(node.operand))

        raise ValueError("Only basic arithmetic is allowed.")

    return evaluate(ast.parse(expression, mode="eval").body)


with st.sidebar:
    st.markdown("## 🔴 STUDY TOOLS")
    st.caption("YOUR PERSONAL LEARNING STUDIO")
    st.divider()

    st.markdown("### 🧮 Quick Calculator")

    expression = st.text_input(
        "Arithmetic expression",
        placeholder="Example: (25 + 15) * 2"
    )

    if st.button("▶ Calculate", use_container_width=True):
        try:
            st.success(f"Result: {safe_calculate(expression)}")
        except Exception as error:
            st.error(str(error))

    st.divider()
    st.markdown("### 🤖 AI ENGINE")
    st.markdown("**Llama 3.1**")
    st.caption("Local language model")
    st.markdown("**Nomic Embed Text**")
    st.caption("Semantic search engine")
    st.divider()

    if st.button("🗑 Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()


# -------------------- HERO --------------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">YOUR PERSONAL LEARNING PLATFORM</div>
    <div class="hero-title">
        WELCOME TO YOUR<br>
        <span style="color:#e50914;">STUDY UNIVERSE</span>
    </div>
    <div class="hero-description">
        One platform. All your notes. Unlimited learning.
        Upload your college PDFs and let your AI study companion
        explain concepts, answer questions, and help you prepare for exams.
    </div>
    <div class="hero-stat">● AI POWERED &nbsp; | &nbsp; PRIVATE LOCAL AI</div>
</div>
""", unsafe_allow_html=True)


# -------------------- SUBJECT CARDS --------------------

st.markdown('<div class="section-title">🎓 Explore Your Subjects</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Choose a study category to start exploring.</div>', unsafe_allow_html=True)

subjects = [
    ("📘", "Data Structures", "Algorithms and core concepts", "Explain data structures and their types."),
    ("🧠", "Machine Learning", "Models, algorithms and AI", "Explain machine learning using simple examples."),
    ("💾", "Database Systems", "SQL, DBMS and normalization", "Explain DBMS normalization with examples."),
    ("📊", "Data Analytics", "EDA, statistics and insights", "Explain exploratory data analysis."),
    ("🐍", "Python Programming", "Programming and practical code", "Explain Python programming fundamentals."),
    ("🎯", "Exam Preparation", "Revision and important questions", "Generate important revision questions from my uploaded notes.")
]

cols = st.columns(3)

for i, subject in enumerate(subjects):
    icon, name, desc, prompt = subject

    with cols[i % 3]:
        st.markdown(f"""
        <div class="subject-card">
            <div class="subject-icon">{icon}</div>
            <div class="subject-name">{name}</div>
            <div class="subject-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"▶ Explore {name}", key=f"subject_{i}", use_container_width=True):
            st.session_state.pending_question = prompt
            st.rerun()


# -------------------- CONTINUE LEARNING --------------------

st.markdown('<div class="section-title">▶ Continue Learning</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Pick up where you left off.</div>', unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    current_pdf = st.session_state.get("current_pdf_name", "No PDF uploaded yet")

    st.markdown(f"""
    <div class="learning-card">
        <div class="learning-label">YOUR CURRENT STUDY SESSION</div>
        <div class="learning-title">📖 {html.escape(current_pdf)}</div>
        <div class="learning-desc">
            Upload a PDF below to begin your personalized AI learning session.
            Your chatbot will retrieve relevant content and provide answers
            with page references.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="learning-card">
        <div class="learning-label">STUDY FEATURES</div>
        <div class="learning-title">⚡ Smart Learning</div>
        <div class="learning-desc">
            Semantic search<br>
            AI explanations<br>
            Page references<br>
            Quick calculations
        </div>
    </div>
    """, unsafe_allow_html=True)


# -------------------- PDF UPLOAD --------------------

st.markdown('<div class="section-title">🎬 Start Your Study Session</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Upload your notes and unlock the AI study experience.</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Upload college notes PDF",
    type=["pdf"],
    help="Choose a text-based PDF file."
)


def extract_chunks(pdf_bytes, chunk_size=800, overlap=100):
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    chunks = []
    metadatas = []

    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()

        if not text:
            continue

        start = 0
        while start < len(text):
            chunk = text[start:start + chunk_size].strip()

            if chunk:
                chunks.append(chunk)
                metadatas.append({"page": page_num})

            start += chunk_size - overlap

    doc.close()
    return chunks, metadatas


def create_embeddings(texts):
    response = ollama.embed(model=EMBED_MODEL, input=texts)
    return response["embeddings"]


def process_pdf(pdf_bytes, filename):
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    if st.session_state.file_hash == file_hash:
        return

    with st.spinner("🎬 Preparing your study content..."):
        chunks, metadatas = extract_chunks(pdf_bytes)

        if not chunks:
            st.error("No readable text was found in this PDF.")
            return

        embeddings = create_embeddings(chunks)

        try:
            client.delete_collection("college_notes")
        except Exception:
            pass

        collection = client.create_collection("college_notes")

        collection.add(
            ids=[f"chunk_{i}" for i in range(len(chunks))],
            documents=chunks,
            metadatas=metadatas,
            embeddings=embeddings
        )

        st.session_state.file_hash = file_hash
        st.session_state.collection = collection
        st.session_state.current_pdf_name = filename
        st.session_state.chat_history = []

        if filename not in st.session_state.recent_pdfs:
            st.session_state.recent_pdfs.insert(0, filename)

        st.session_state.recent_pdfs = st.session_state.recent_pdfs[:5]

        st.success(f"🎉 Ready to study! Created {len(chunks)} searchable chunks.")


if uploaded_file:
    process_pdf(uploaded_file.getvalue(), uploaded_file.name)


# -------------------- RECENT PDFS --------------------

st.markdown('<div class="section-title">🗂 Recently Opened Notes</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Your recent documents in this session.</div>', unsafe_allow_html=True)

if st.session_state.recent_pdfs:
    recent_cols = st.columns(3)

    for i, filename in enumerate(st.session_state.recent_pdfs):
        with recent_cols[i % 3]:
            st.markdown(f"""
            <div class="recent-card">
                <div style="font-size:25px;">📄</div>
                <div style="font-weight:800;margin-top:8px;">
                    {html.escape(filename)}
                </div>
                <div style="color:#999;font-size:12px;margin-top:5px;">
                    PDF DOCUMENT
                </div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.info("Your recently opened PDFs will appear here after you upload a document.")


# -------------------- SUGGESTED QUESTIONS --------------------

st.markdown('<div class="section-title">🔥 Suggested For You</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Start with one of these questions.</div>', unsafe_allow_html=True)

suggestions = [
    "Summarize this chapter in simple words.",
    "Explain the most important concepts.",
    "Generate 10 exam questions from these notes.",
    "Explain this topic with an example."
]

suggestion_cols = st.columns(2)

for i, prompt in enumerate(suggestions):
    with suggestion_cols[i % 2]:
        st.markdown(f"""
        <div class="suggest-card">
            <div style="color:#e50914;font-size:11px;font-weight:900;letter-spacing:1px;">
                RECOMMENDED QUESTION
            </div>
            <div style="color:white;font-weight:700;margin-top:8px;">
                {html.escape(prompt)}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("▶ Ask AI", key=f"suggest_{i}", use_container_width=True):
            st.session_state.pending_question = prompt
            st.rerun()


# -------------------- CHATBOT --------------------

st.markdown('<div class="section-title">💬 AI Study Chat</div>', unsafe_allow_html=True)

if "collection" in st.session_state:

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask your notes anything...")

    if st.session_state.pending_question:
        question = st.session_state.pending_question
        st.session_state.pending_question = None

    if question:

        st.session_state.chat_history.append(
            {"role": "user", "content": question}
        )

        with st.spinner("🔴 Searching your notes..."):

            query_embedding = create_embeddings([question])[0]

            results = st.session_state.collection.query(
                query_embeddings=[query_embedding],
                n_results=4,
                include=["documents", "metadatas"]
            )

            documents = results["documents"][0]
            metadatas = results["metadatas"][0]

            context = "\n\n".join(
                f"[Page {metadata['page']}]\n{document}"
                for document, metadata in zip(documents, metadatas)
            )

            prompt = f"""
You are a helpful College Notes Assistant.

Answer ONLY using the provided context.
If the answer is unavailable, say:
"The answer is not available in the uploaded notes."

Use simple language. Mention page references.
Do not invent facts.

CONTEXT:
{context}

QUESTION:
{question}
"""

            response = ollama.chat(
                model=LLM_MODEL,
                messages=[{"role": "user", "content": prompt}]
            )

            answer = response["message"]["content"]

            pages = sorted(set(metadata["page"] for metadata in metadatas))

            answer += "\n\n**📄 Source Pages:** " + ", ".join(map(str, pages))

            st.session_state.chat_history.append(
                {"role": "assistant", "content": answer}
            )

        st.rerun()

else:
    st.info("🎬 Upload your PDF to unlock the AI Study Chat.")
