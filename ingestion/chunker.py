"""ingestion/chunker.py — Découpage de texte en chunks."""
import re

class TextChunker:
    def __init__(self, chunk_size=512, overlap=64):
        self.chunk_size = chunk_size
        self.overlap    = overlap

    def chunk_text(self, text: str) -> list:
        words = text.split()
        chunks, i = [], 0
        while i < len(words):
            chunk = " ".join(words[i:i+self.chunk_size])
            chunks.append({"text": chunk, "start": i, "end": min(i+self.chunk_size, len(words))})
            i += self.chunk_size - self.overlap
        return chunks

    def chunk_by_section(self, text: str) -> list:
        sections = re.split(r'\n(?=\d+\.|[A-Z][A-Z ]{3,}\n)', text)
        return [{"text": s.strip(), "type": "section"} for s in sections if s.strip()]
