# 🧠 MindVault – AI-Powered Knowledge Assistant

MindVault is a personal AI-powered knowledge management application that transforms documents into searchable knowledge using Retrieval-Augmented Generation (RAG).

Users can upload PDF, DOCX, and TXT files, ask questions in natural language, and receive AI-generated answers based on the content of their documents.

## ✨ Features

- 📄 Upload PDF, DOCX, and TXT documents.
- 🔍 Semantic search using FAISS vector database.
- 🤖 AI-powered answers using Google Gemini.
- 📚 Context-aware responses with source references.
- 💬 Chat history persistence.
- 🗂️ Document management and deletion.
- 🎯 Search across all documents or a selected document.
- 💻 Local document and index storage.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | User interface |
| Google Gemini | AI and embeddings |
| FAISS | Vector similarity search |
| RAG | Context-based answer generation |

## 📁 Project Structure

```text
MindVault/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── style.css
│
├── modules/
│   ├── ai_assistant.py
│   ├── chat_memory.py
│   ├── document_processor.py
│   ├── embeddings.py
│   └── vector_store.py
│
└── data/  (local application data)
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nikkijo2411-glitch/MindVault-AI-Knowledge-Assistant.git
cd MindVault-AI-Knowledge-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Gemini API Key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your API key to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

## 🔐 Privacy

Uploaded documents, extracted text, vector indexes, and chat history are stored locally. Relevant document passages and prompts are sent to Google's Gemini API for AI processing.

Avoid uploading confidential information unless you are comfortable with this processing.

## 🚀 Future Enhancements

- Multi-user authentication
- Cloud-based document storage
- Improved document analytics
- Additional file format support
- Advanced knowledge retrieval

## 📸 Application Screenshots

### Dashboard
![MindVault Dashboard](screenshots/dashboard.png)

### AI Assistant
![AI Assistant](screenshots/ai-assistant.png)

### My Library
![My Library](screenshots/my-library.png)

### Source References
![Source References](screenshots/source-references.png)

## 👩‍💻 Developer

**MindVault – AI-Powered Knowledge Assistant**

Developed as a final-year B.Tech Computer Science and Engineering project.
