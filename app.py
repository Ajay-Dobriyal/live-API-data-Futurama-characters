# app.py
import streamlit as st
from rag.rag_search import query_rag
from sentence_transformers import SentenceTransformer
import os
import json
import faiss

st.set_page_config(page_title="Futurama Knowledge Lab", page_icon="F", layout="centered")
st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(80, 119, 255, .18), transparent 38%),
            #0d1325;
        color: #edf1ff;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 900px;
        padding: 3rem 2rem 5rem;
    }
    .hero {
        border: 1px solid rgba(168, 183, 237, .18);
        border-radius: 24px;
        padding: 2rem;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, rgba(33, 45, 80, .9), rgba(17, 26, 48, .82));
        box-shadow: 0 24px 70px rgba(0, 0, 0, .22);
        animation: hero-enter .65s cubic-bezier(.2, .75, .25, 1) both;
        position: relative;
        overflow: hidden;
    }
    .hero::after {
        background: radial-gradient(circle, rgba(156, 235, 217, .2), transparent 68%);
        border-radius: 50%;
        content: "";
        height: 15rem;
        position: absolute;
        right: -6rem;
        top: -8rem;
        width: 15rem;
        pointer-events: none;
        animation: glow-drift 7s ease-in-out infinite alternate;
    }
    @keyframes hero-enter {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes glow-drift {
        from { transform: translate(-8px, 8px) scale(.92); opacity: .65; }
        to { transform: translate(10px, -6px) scale(1.08); opacity: 1; }
    }
    .eyebrow {
        color: #9cebd9;
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .15em;
        text-transform: uppercase;
    }
    .hero h1 {
        color: #f3f5ff;
        font-size: clamp(2.2rem, 6vw, 3.5rem);
        letter-spacing: -.05em;
        line-height: 1.05;
        margin: .9rem 0;
    }
    .hero p { color: #b7c1df; margin: 0; }
    [data-testid="stTextInput"] input {
        background: #171f36;
        border: 1px solid rgba(168, 183, 237, .22);
        border-radius: 12px;
        color: #edf1ff;
        min-height: 3rem;
    }
    [data-testid="stButton"] button {
        background: #9cebd9;
        border: 0;
        border-radius: 999px;
        color: #10251f;
        font-weight: 700;
        min-height: 2.8rem;
        padding: 0 1.5rem;
        transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
    }
    [data-testid="stButton"] button:hover {
        box-shadow: 0 10px 28px rgba(156, 235, 217, .2);
        filter: brightness(1.05);
        transform: translateY(-2px);
    }
    [data-testid="stAlert"] { border-radius: 14px; }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            scroll-behavior: auto !important;
            transition-duration: .01ms !important;
        }
    }
    </style>
    <div class="hero">
        <div class="eyebrow">Live character data · Retrieval augmented answers</div>
        <h1>Welcome to the<br>Futurama Knowledge Lab.</h1>
        <p>Ask a question and explore answers grounded in the character archive.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Initialize embedding model (reuse same as consumer/rag)
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# Load FAISS index and text DB (same as your consumer/rag setup)
RAG_DIR = os.path.join(os.path.dirname(__file__), "rag")
FAISS_INDEX_FILE = os.path.join(RAG_DIR, "faiss_index.idx")
TEXT_STORE_PATH = os.path.join(RAG_DIR, "text_store.json")

# Load FAISS index
index = faiss.read_index(FAISS_INDEX_FILE)

# Load text DB
with open(TEXT_STORE_PATH, "r", encoding="utf-8") as f:
    text_db = json.load(f)

def simple_similarity_search(query, k=3):
    q_emb = embed_model.encode(query).astype("float32")
    q_emb = q_emb.reshape(1, -1)
    D, I = index.search(q_emb, k)
    retrieved = [text_db[i] for i in I[0] if i < len(text_db)]
    return retrieved

# User input
st.markdown("### Ask the archive")
query = st.text_input("Your question", placeholder="What species is Kif?")

if st.button("Get Answer") and query:
    try:
        # Show retrieved context chunks
        retrieved_chunks = simple_similarity_search(query, k=3)
        with st.expander("Explore the retrieved character context"):
            for chunk in retrieved_chunks:
                st.markdown(f"- {chunk}")

        # Call RAG and the local language model
        answer = query_rag(query, k=3)
        st.success(answer)
    except Exception as e:
        st.error(f"Error: {e}")
