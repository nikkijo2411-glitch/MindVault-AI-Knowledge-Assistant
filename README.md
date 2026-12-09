# MindVault — Your AI-Powered Knowledge Memory

MindVault is a local-first Streamlit application for uploading documents and asking questions about their contents using Gemini and FAISS.

## Features

- Upload PDF, DOCX, and TXT documents
- Extract text and split it into overlapping chunks
- Generate Gemini embeddings
- Build and persist FAISS vector indexes
- Semantic search across one or all documents
- Retrieval-augmented answers using Gemini
- Follow-up question context from recent chat history
- Persistent chat history across app restarts
- Source document names shown with answers
- Delete documents and their local indexes
- Local document, index, chunk, and chat storage
- Export chat history from the app's data file

## Requirements

- Windows, macOS, or Linux
- Python 3.10+
- A Google Gemini API key

## Setup on Windows (PowerShell)

1. Extract the ZIP file.
2. Open the `MindVault` folder in VS Code.
3. Open the VS Code terminal.
4. Create and activate a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

5. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

6. Copy `.env.example` to `.env` and put your Gemini API key in `.env`:

```text
GEMINI_API_KEY=your_real_key_here
```

Do not share or upload your `.env` file.

7. Start MindVault:

```powershell
python -m streamlit run app.py
```

The browser should open at the local Streamlit address, usually `http://localhost:8501`.

## Project structure

```text
MindVault/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── modules/
│   ├── document_processor.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── ai_assistant.py
│   └── chat_memory.py
├── assets/
│   └── style.css
└── data/
    ├── documents/
    ├── indexes/
    ├── chunks/
    └── chat_history/
```

## Local data

MindVault stores uploaded originals, extracted text/chunks, FAISS indexes, and chat history under `data/`. Back up this folder to preserve your library. Do not delete individual index/chunk files manually while keeping their document metadata.

## How it works

1. A document is parsed into text.
2. Text is split into overlapping chunks.
3. Gemini creates document embeddings.
4. FAISS stores normalized vectors for similarity search.
5. A question is embedded and matched against document chunks.
6. Gemini receives the retrieved passages plus recent conversation context and generates an answer.
7. MindVault displays source filenames.

## Privacy note

Files and indexes are stored locally. To answer questions, MindVault sends the question and retrieved document passages to Google's Gemini API. Avoid uploading confidential or sensitive material unless you are comfortable with this processing.

## Troubleshooting

- **API key not found:** Check that `.env` is in the same folder as `app.py`, and that it contains `GEMINI_API_KEY=...`.
- **Package install issue:** Use Python 3.10–3.12 and run `python -m pip install -r requirements.txt`.
- **No text extracted from PDF:** Scanned/image-only PDFs need OCR; this version extracts selectable PDF text.
- **Embedding/model error:** Check internet connectivity, API key validity, and Gemini API access/quota.
- **Port already in use:** Run `python -m streamlit run app.py --server.port 8502`.

## Academic project description

MindVault demonstrates document ingestion, text chunking, dense vector embeddings, approximate/exact similarity retrieval with FAISS, and retrieval-augmented generation (RAG) using a large language model.
