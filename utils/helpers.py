"""utils/helpers.py — Fonctions utilitaires."""
import re, json
from datetime import datetime
from pathlib import Path

def slugify(text: str) -> str:
    return re.sub(r'[^a-z0-9_]', '_', text.lower())[:50]

def now_str() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def save_json(data: dict, path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def load_json(path: str) -> dict:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

def truncate(text: str, n: int = 200) -> str:
    return text[:n] + "..." if len(text) > n else text

def format_ref(ref: dict) -> str:
    return f"{ref.get('authors','?')} ({ref.get('year','?')}) — {ref.get('title','?')}"
