import json
from config import CHAT_HISTORY_FILE, ensure_directories

def load_history():
    ensure_directories()
    if not CHAT_HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(CHAT_HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_history(history):
    ensure_directories()
    CHAT_HISTORY_FILE.write_text(
        json.dumps(history[-200:], ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def clear_history():
    ensure_directories()
    CHAT_HISTORY_FILE.write_text("[]", encoding="utf-8")

def export_history(history):
    return json.dumps(history, ensure_ascii=False, indent=2)
