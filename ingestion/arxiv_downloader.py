"""ingestion/arxiv_downloader.py — Téléchargement ArXiv."""
import urllib.request, urllib.parse, os
from pathlib import Path

class ArxivDownloader:
    BASE = "http://export.arxiv.org/api/query?"

    def __init__(self, output_dir="data/pdfs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.downloaded = []

    def search(self, query: str, max_results: int = 10) -> list:
        try:
            import xml.etree.ElementTree as ET
            params = urllib.parse.urlencode({"search_query":f"all:{query}",
                                             "max_results":max_results,"sortBy":"relevance"})
            with urllib.request.urlopen(self.BASE+params, timeout=10) as r:
                xml_data = r.read().decode("utf-8")
            ns = {"a":"http://www.w3.org/2005/Atom"}
            root = ET.fromstring(xml_data)
            results = []
            for e in root.findall("a:entry",ns):
                arxiv_id = e.find("a:id",ns).text.split("/abs/")[-1]
                results.append({
                    "arxiv_id": arxiv_id,
                    "title": e.find("a:title",ns).text.strip(),
                    "authors": [a.find("a:name",ns).text for a in e.findall("a:author",ns)],
                    "published": e.find("a:published",ns).text[:10],
                    "abstract": e.find("a:summary",ns).text.strip()[:400],
                    "pdf_url": f"https://arxiv.org/pdf/{arxiv_id}",
                })
            return results
        except Exception as e:
            return [{"error": str(e), "title":"ArXiv inaccessible","arxiv_id":"N/A",
                     "authors":[],"published":"N/A","abstract":"Connexion requise"}]

    def download_pdf(self, arxiv_id: str) -> str:
        url = f"https://arxiv.org/pdf/{arxiv_id}"
        path = self.output_dir / f"{arxiv_id.replace('/','_')}.pdf"
        if path.exists():
            return str(path)
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"PhDLab/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                path.write_bytes(r.read())
            self.downloaded.append(str(path))
            return str(path)
        except Exception as e:
            return f"Erreur téléchargement: {e}"
