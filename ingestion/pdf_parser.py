"""ingestion/pdf_parser.py — Parsing PDF d'articles scientifiques."""
import os, re
from pathlib import Path

class PDFParser:
    def __init__(self, cache_dir="data/pdfs"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.parsed = {}

    def parse_file(self, path: str) -> dict:
        path = Path(path)
        if not path.exists():
            return {"error": f"Fichier introuvable: {path}"}
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                text = "\n".join(p.extract_text() or "" for p in pdf.pages)
                n_pages = len(pdf.pages)
        except ImportError:
            text = f"[pdfplumber non installé — pip install pdfplumber]\nFichier: {path}"
            n_pages = 0
        result = {"path": str(path), "text": text, "n_pages": n_pages,
                  "title": self._extract_title(text),
                  "abstract": self._extract_abstract(text)}
        self.parsed[path.stem] = result
        return result

    def _extract_title(self, text: str) -> str:
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        return lines[0][:200] if lines else "Titre non détecté"

    def _extract_abstract(self, text: str) -> str:
        m = re.search(r'(?:abstract|résumé)[:\s]*(.{100,1000}?)(?:introduction|keywords|1\.|I\.)', 
                      text, re.IGNORECASE | re.DOTALL)
        return m.group(1).strip() if m else text[:500]

    def list_cached(self) -> list:
        return list(self.parsed.keys())
