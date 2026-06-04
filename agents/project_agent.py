"""
agents/project_agent.py — Agent de Gestion de Projets
======================================================
Crée, organise et suit les projets de recherche.
"""
import json
from datetime import datetime
from pathlib import Path
from agents.base_agent import BaseAgent


class ProjectAgent(BaseAgent):
    """Agent de gestion des projets de recherche doctoral."""

    STATUS = ["planned", "active", "paused", "completed", "archived"]

    def __init__(self, llm=None, projects_dir: str = "data/projects"):
        super().__init__("ProjectAgent", llm)
        self.projects_dir = Path(projects_dir)
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.projects = {}
        self._load_projects()

    def _load_projects(self):
        for f in self.projects_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                self.projects[data["id"]] = data
            except Exception:
                pass

    def _save_project(self, proj_id: str):
        p = self.projects.get(proj_id)
        if p:
            path = self.projects_dir / f"{proj_id}.json"
            path.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")

    def create_project(self, title: str, description: str = "",
                        tags: list = None) -> str:
        proj_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.projects[proj_id] = {
            "id": proj_id, "title": title, "description": description,
            "status": "active", "tags": tags or [],
            "tasks": [], "notes": [], "refs": [], "simulations": [],
            "created": datetime.now().isoformat(),
            "modified": datetime.now().isoformat(),
        }
        self._save_project(proj_id)
        self.success(f"Projet créé : [{proj_id}] {title}")
        return proj_id

    def add_task(self, proj_id: str, task: str, priority: str = "normal") -> bool:
        if proj_id not in self.projects:
            self.error(f"Projet {proj_id} introuvable")
            return False
        self.projects[proj_id]["tasks"].append({
            "text": task, "done": False, "priority": priority,
            "created": datetime.now().isoformat(),
        })
        self.projects[proj_id]["modified"] = datetime.now().isoformat()
        self._save_project(proj_id)
        return True

    def complete_task(self, proj_id: str, task_idx: int) -> bool:
        try:
            self.projects[proj_id]["tasks"][task_idx]["done"] = True
            self.projects[proj_id]["tasks"][task_idx]["completed"] = datetime.now().isoformat()
            self._save_project(proj_id)
            return True
        except Exception:
            return False

    def add_note(self, proj_id: str, note: str) -> bool:
        if proj_id not in self.projects:
            return False
        self.projects[proj_id]["notes"].append({
            "text": note, "created": datetime.now().isoformat()
        })
        self._save_project(proj_id)
        return True

    def add_simulation(self, proj_id: str, sim_info: dict) -> bool:
        if proj_id not in self.projects:
            return False
        sim_info["added"] = datetime.now().isoformat()
        self.projects[proj_id]["simulations"].append(sim_info)
        self._save_project(proj_id)
        return True

    def set_status(self, proj_id: str, status: str) -> bool:
        if status not in self.STATUS:
            self.error(f"Statut invalide: {status}")
            return False
        if proj_id in self.projects:
            self.projects[proj_id]["status"] = status
            self._save_project(proj_id)
            return True
        return False

    def get_project(self, proj_id: str) -> dict:
        return self.projects.get(proj_id, {})

    def list_projects(self, status: str = None) -> list:
        projs = list(self.projects.values())
        if status:
            projs = [p for p in projs if p.get("status") == status]
        return sorted(projs, key=lambda x: x.get("modified",""), reverse=True)

    def delete_project(self, proj_id: str) -> bool:
        if proj_id in self.projects:
            del self.projects[proj_id]
            path = self.projects_dir / f"{proj_id}.json"
            if path.exists():
                path.unlink()
            self.success(f"Projet supprimé : {proj_id}")
            return True
        return False

    def generate_report(self, proj_id: str) -> str:
        p = self.get_project(proj_id)
        if not p:
            return "Projet introuvable"
        done = sum(1 for t in p["tasks"] if t.get("done"))
        total = len(p["tasks"])
        report = (
            f"╔══════════════════════════════╗\n"
            f"║ Rapport Projet : {p['title'][:25]}\n"
            f"╚══════════════════════════════╝\n"
            f"Statut    : {p['status']}\n"
            f"Créé le   : {p['created'][:10]}\n"
            f"Tâches    : {done}/{total} complétées\n"
            f"Notes     : {len(p['notes'])}\n"
            f"Sims.     : {len(p['simulations'])}\n"
            f"Tags      : {', '.join(p['tags'])}\n\n"
            f"Description:\n{p.get('description','N/A')}\n"
        )
        if p["tasks"]:
            report += "\nTâches :\n"
            for t in p["tasks"]:
                icon = "✅" if t["done"] else "⬜"
                report += f"  {icon} [{t.get('priority','normal')}] {t['text']}\n"
        return report
