from pathlib import Path

APP_NAME = "MindVault"
APP_ICON = "🧠"
GEMINI_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
INDEXES_DIR = DATA_DIR / "indexes"
CHUNKS_DIR = DATA_DIR / "chunks"
CHAT_HISTORY_DIR = DATA_DIR / "chat_history"
CHAT_HISTORY_FILE = CHAT_HISTORY_DIR / "history.json"

def ensure_directories():
    for folder in [DATA_DIR, DOCUMENTS_DIR, INDEXES_DIR, CHUNKS_DIR, CHAT_HISTORY_DIR]:
        folder.mkdir(parents=True, exist_ok=True)
