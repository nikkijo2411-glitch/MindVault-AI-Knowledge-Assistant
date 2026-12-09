import streamlit as st
from dotenv import load_dotenv
from google import genai
from pathlib import Path
import json
import time

from config import (
    APP_NAME, APP_ICON, GEMINI_MODEL, DATA_DIR, DOCUMENTS_DIR,
    CHAT_HISTORY_FILE, ensure_directories
)
from modules.document_processor import process_uploaded_file
from modules.vector_store import (
    save_document_index, search_documents, delete_document_index
)
from modules.ai_assistant import generate_answer
from modules.chat_memory import load_history, save_history, clear_history, export_history

load_dotenv()
ensure_directories()

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

import os

try:
    API_KEY = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    API_KEY = ""

if not API_KEY:
    API_KEY = os.getenv("GEMINI_API_KEY", "")

API_KEY = str(API_KEY).strip()
client = genai.Client(api_key=API_KEY) if API_KEY else None

if "page" not in st.session_state:


if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = load_history()
if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

# ---------- Styling ----------
CSS_PATH = Path(__file__).parent / "assets" / "style.css"
if CSS_PATH.exists():
    st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

def get_documents():
    """Read document metadata from the local manifest."""
    manifest = DATA_DIR / "documents.json"
    if not manifest.exists():
        return {}
    try:
        return json.loads(manifest.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

def save_documents(documents):
    (DATA_DIR / "documents.json").write_text(
        json.dumps(documents, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def format_bytes(size):
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"

documents = get_documents()

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-icon">✦</div>'
        '<div><div class="brand-name">MindVault</div>'
        '<div class="brand-tag">YOUR PERSONAL KNOWLEDGE SPACE</div></div></div>',
        unsafe_allow_html=True
    )
    st.divider()
    nav_items = ["Dashboard", "AI Assistant", "My Library", "About"]
    selected_page = st.radio(
        "WORKSPACE", nav_items,
        index=nav_items.index(st.session_state.page)
        if st.session_state.page in nav_items else 0,
        label_visibility="visible"
    )
    st.session_state.page = selected_page
    st.divider()
    st.markdown(
        '<div class="sidebar-note"><span class="pulse"></span> '
        'Gemini AI workspace</div>', unsafe_allow_html=True
    )
    st.caption("MindVault · Local edition")

# ---------- Header ----------
def page_header(eyebrow, title, description):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-description">{description}</div>', unsafe_allow_html=True)

def require_client():
    if not API_KEY or client is None:
        st.error("Gemini API key not found. Add GEMINI_API_KEY to your .env file and restart MindVault.")
        st.stop()


def render_sources(sources):
    if sources:
        with st.expander("📚 Sources used", expanded=False):
            for source in sources:

                # Support older chat history entries
                if isinstance(source, str):
                    st.markdown(f"- 📄 `{source}`")
                    continue

                document = source.get("document", "Unknown document")
                page = source.get("page")
                text = source.get("text", "")
                score = source.get("score", 0)

                page_label = (
                    f"Page {page}"
                    if page is not None
                    else "Page unavailable"
                )

                st.markdown(f"**📄 {document}**")
                st.caption(
                    f"{page_label} · Relevance: {score:.3f}"
                )

                if text:
                    st.markdown(
                        f"> {text}"
                    )

                st.divider()

# ---------- Dashboard ----------
if st.session_state.page == "Dashboard":
    page_header("YOUR KNOWLEDGE, IN ONE PLACE", "Welcome to MindVault ✦",
                "A private AI-powered space to organize documents, search meaning, and remember what matters.")

    st.markdown(
        '<div class="hero"><div class="hero-kicker">YOUR PERSONAL AI KNOWLEDGE BASE</div>'
        '<div class="hero-title">Think less about finding.<br>More about discovering.</div>'
        '<div class="hero-copy">Bring your documents together and ask questions in natural language. '
        'MindVault finds the relevant information and gives answers grounded in your files.</div></div>',
        unsafe_allow_html=True
    )

    total_docs = len(documents)
    total_chunks = sum(int(item.get("chunks", 0)) for item in documents.values())
    total_size = sum(int(item.get("size", 0)) for item in documents.values())

    c1, c2, c3 = st.columns(3)
    for col, label, value, hint in [
        (c1, "Documents", total_docs, "Files in your library"),
        (c2, "Knowledge chunks", total_chunks, "Searchable text segments"),
        (c3, "Storage used", format_bytes(total_size), "Stored on this device"),
    ]:
        with col:
            st.markdown(
                f'<div class="stat-card"><div class="stat-label">{label}</div>'
                f'<div class="stat-value">{value}</div><div class="stat-hint">{hint}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown('<div class="section-heading">Explore your workspace</div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        st.markdown('<div class="feature-card"><div class="feature-icon">⌕</div>'
                    '<div class="feature-title">Ask your knowledge</div>'
                    '<div class="feature-copy">Search across your files and get grounded answers with source references.</div></div>',
                    unsafe_allow_html=True)
        if st.button("Open AI Assistant", use_container_width=True):
            st.session_state.page = "AI Assistant"
            st.rerun()
    with b:
        st.markdown('<div class="feature-card"><div class="feature-icon">▤</div>'
                    '<div class="feature-title">Build your library</div>'
                    '<div class="feature-copy">Upload PDF, Word, and text files to create your personal knowledge base.</div></div>',
                    unsafe_allow_html=True)
        if st.button("Open My Library", use_container_width=True):
            st.session_state.page = "My Library"
            st.rerun()

    if documents:
        st.markdown('<div class="section-heading">Recently added</div>', unsafe_allow_html=True)
        for name, meta in list(documents.items())[-5:][::-1]:
            st.markdown(
                f'<div class="doc-row"><span class="doc-symbol">▤</span>'
                f'<span class="doc-name">{name}</span>'
                f'<span class="doc-meta">{meta.get("chunks", 0)} chunks · {format_bytes(meta.get("size", 0))}</span></div>',
                unsafe_allow_html=True
            )
    else:
        st.info("Your library is empty. Start by uploading your first document.")

# ---------- Library ----------
elif st.session_state.page == "My Library":
    page_header("YOUR PRIVATE COLLECTION", "My Library",
                "Upload documents and let MindVault turn them into searchable knowledge.")
    require_client()

    with st.container(border=True):
        st.markdown("#### Add documents")
        st.caption("Supported formats: PDF, DOCX, TXT · Files are stored locally on this computer.")
        uploads = st.file_uploader(
            "Choose files",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            help="You can select multiple files at once."
        )
        if uploads and st.button("✨ Process selected files", type="primary"):
            progress = st.progress(0, text="Preparing your documents...")
            added, skipped, errors = 0, 0, []
            for idx, uploaded in enumerate(uploads):
                safe_name = Path(uploaded.name).name
                if safe_name in documents:
                    skipped += 1
                    progress.progress((idx + 1) / len(uploads), text=f"Skipping {safe_name}...")
                    continue
                try:
                    raw = uploaded.getvalue()
                    text, chunks = process_uploaded_file(safe_name, raw)
                    if not text.strip() or not chunks:
                        raise ValueError("No readable text was found in this file.")
                    progress.progress((idx + 0.5) / len(uploads), text=f"Creating search index for {safe_name}...")
                    save_document_index(client, safe_name, chunks)
                    destination = DOCUMENTS_DIR / safe_name
                    destination.write_bytes(raw)
                    documents[safe_name] = {
                        "size": len(raw),
                        "chunks": len(chunks),
                        "characters": len(text),
                        "added_at": time.strftime("%Y-%m-%d %H:%M"),
                    }
                    # Store extracted text and chunks for local persistence.
                    (DATA_DIR / "chunks" / f"{safe_name}.json").write_text(
                        json.dumps({"text": text, "chunks": chunks}, ensure_ascii=False),
                        encoding="utf-8"
                    )
                    added += 1
                except Exception as exc:
                    errors.append(f"{safe_name}: {exc}")
                progress.progress((idx + 1) / len(uploads), text=f"Processed {idx + 1}/{len(uploads)}")
            save_documents(documents)
            progress.empty()
            if added:
                st.success(f"Successfully added {added} document(s) to your library.")
            if skipped:
                st.info(f"Skipped {skipped} file(s) that were already in the library.")
            for error in errors:
                st.error(error)
            st.rerun()

    
    st.markdown(
        '<div class="section-heading">📁 Your documents</div>',
        unsafe_allow_html=True
    )

    if not documents:
        st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">📂</div>
                <div class="empty-title">Your library is waiting!</div>
                <div class="empty-description">
                    No documents added yet. Upload your first PDF,
                    Word document or text file to build your AI knowledge base.
                </div>
                <div class="empty-tag">✨ Start building your knowledge</div>
            </div>
        """, unsafe_allow_html=True)

    else:
        st.caption(f"{len(documents)} document(s) stored locally.")

        for name, meta in list(documents.items()):
            with st.container(border=True):
                left, right = st.columns([5, 1])

                with left:
                    st.markdown(f"**▤ {name}**")
                    st.caption(
                        f"{meta.get('chunks', 0)} chunks · "
                        f"{meta.get('characters', 0):,} characters · "
                        f"{format_bytes(meta.get('size', 0))} · "
                        f"Added {meta.get('added_at', 'date unavailable')}"
                    )

                with right:
                    if st.button("Delete", key=f"delete_{name}"):
                        try:
                            (DOCUMENTS_DIR / name).unlink(missing_ok=True)
                            (DATA_DIR / "chunks" / f"{name}.json").unlink(missing_ok=True)
                            delete_document_index(name)
                            documents.pop(name, None)
                            save_documents(documents)
                            st.success(f"Deleted {name}")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Could not delete {name}: {exc}")



# ---------- AI Assistant ----------
elif st.session_state.page == "AI Assistant":
    page_header("ASK, EXPLORE, UNDERSTAND", "AI Assistant",
                "Ask questions about your documents. Follow-up questions use your conversation context.")
    require_client()

    if not documents:
        st.info("Upload at least one document in My Library before asking questions.")
        if st.button("Go to My Library", type="primary"):
            st.session_state.page = "My Library"
            st.rerun()
    else:
        doc_names = list(documents.keys())
        selected_doc = st.selectbox("Search in", ["All Documents"] + doc_names)
        chat_col, action_col = st.columns([5, 1])
        with chat_col:
            st.caption(f"Knowledge sources available: {len(doc_names)}")
        with action_col:
            if st.button("Clear chat", use_container_width=True):
                clear_history()
                st.session_state.chat_history = []
                st.rerun()

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message.get("sources"):
                    render_sources(message["sources"])

        question = st.chat_input("Ask something about your documents...")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            save_history(st.session_state.chat_history)
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Searching your knowledge..."):
                    try:
                        search_names = doc_names if selected_doc == "All Documents" else [selected_doc]
                        retrieved = search_documents(client, question, search_names, top_k=3)
                        if not retrieved:
                            answer = ("I couldn't find relevant information in the selected uploaded documents. "
                                      "Try rephrasing the question or uploading a document that covers this topic.")
                            sources = []
                        else:
                            # Keep only relevant passages; chat history is context, not a source of new facts.
                            answer = generate_answer(
                                client,
                                question,
                                retrieved,
                                st.session_state.chat_history[-9:-1]
                            )
                            sources = retrieved
                        st.markdown(answer)
                        render_sources(sources)
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })
                        save_history(st.session_state.chat_history)
                    except Exception as exc:
                        st.error(f"AI assistant error: {exc}")

        with st.expander("How answers are generated"):
            st.write("MindVault embeds your question, retrieves similar document passages with FAISS, "
                     "then asks Gemini to answer using those passages and recent chat context. "
                     "Source filenames are shown with each answer.")

# ---------- About ----------
elif st.session_state.page == "About":
    page_header("ABOUT THE APPLICATION", "About MindVault ✦",
                "A personal knowledge assistant built with retrieval-augmented generation.")
    st.markdown(
        '<div class="hero"><div class="hero-kicker">PROJECT OVERVIEW</div>'
        '<div class="hero-title">Your files become<br>conversational knowledge.</div>'
        '<div class="hero-copy">MindVault combines document processing, vector search, and generative AI '
        'to help you retrieve information from your own collection.</div></div>',
        unsafe_allow_html=True
    )
    st.markdown("### Technology stack")
    tech1, tech2, tech3 = st.columns(3)
    tech1.markdown("**Python & Streamlit**  \nApplication and interface")
    tech2.markdown("**Google Gemini**  \nEmbeddings and answer generation")
    tech3.markdown("**FAISS**  \nSemantic vector retrieval")
    st.markdown("### Privacy and storage")
    st.write("Uploaded files, extracted text, vector indexes, and chat history are stored in the local "
             "`data/` folder of this project. Gemini API requests send document passages and prompts to "
             "Google's API for processing. Do not upload confidential or sensitive documents unless you "
             "are comfortable with that data being processed by the API.")
