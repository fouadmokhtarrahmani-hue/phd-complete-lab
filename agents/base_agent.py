"""
agents/base_agent.py — Classe de Base des Agents
=================================================
Fournit logging, historique, mémoire, communication
inter-agents et interface LLM unifiée.
"""
import json
from datetime import datetime
from typing import Any, Optional


class BaseAgent:
    """Classe de base pour tous les agents du PhD Lab."""

    def __init__(self, name: str, llm=None, verbose: bool = True):
        self.name      = name
        self.llm       = llm
        self.verbose   = verbose
        self.history   = []
        self.memory    = {}          # mémoire persistante key→value
        self.created   = datetime.now().isoformat()
        self._peers    = {}          # agents frères enregistrés

    # ── Logging ──────────────────────────────────────────────────────
    def log(self, msg: str, level: str = "INFO"):
        ts    = datetime.now().strftime("%H:%M:%S")
        icons = {"INFO":"ℹ️","SUCCESS":"✅","WARNING":"⚠️","ERROR":"❌","DEBUG":"🔍"}
        icon  = icons.get(level, "•")
        entry = {"ts": ts, "level": level, "agent": self.name, "msg": msg}
        self.history.append(entry)
        if self.verbose:
            print(f"  [{ts}] {icon} [{self.name}] {msg}")

    def success(self, msg):  self.log(msg, "SUCCESS")
    def warning(self, msg):  self.log(msg, "WARNING")
    def error(self, msg):    self.log(msg, "ERROR")
    def debug(self, msg):    self.log(msg, "DEBUG")

    # ── Mémoire ───────────────────────────────────────────────────────
    def remember(self, key: str, value: Any):
        self.memory[key] = {"value": value, "ts": datetime.now().isoformat()}

    def recall(self, key: str, default=None) -> Any:
        return self.memory.get(key, {}).get("value", default)

    def forget(self, key: str):
        self.memory.pop(key, None)

    # ── Communication inter-agents ────────────────────────────────────
    def register_peer(self, agent: "BaseAgent"):
        self._peers[agent.name] = agent

    def send_to(self, agent_name: str, message: dict) -> Any:
        if agent_name not in self._peers:
            self.warning(f"Agent '{agent_name}' non enregistré")
            return None
        return self._peers[agent_name].receive(self.name, message)

    def receive(self, sender: str, message: dict) -> Any:
        self.log(f"Message reçu de [{sender}]: {str(message)[:80]}")
        return {"status": "received", "agent": self.name}

    # ── LLM ───────────────────────────────────────────────────────────
    def ask_llm(self, prompt: str, system: str = "") -> str:
        if self.llm is None:
            return f"[LLM non connecté — {self.name}]"
        try:
            return self.llm.generate(prompt=prompt, system=system)
        except Exception as e:
            self.error(f"Erreur LLM: {e}")
            return f"[Erreur LLM: {e}]"

    def ask_llm_stream(self, prompt: str, system: str = ""):
        if self.llm is None:
            yield "[LLM non connecté]"
            return
        try:
            yield from self.llm.generate_stream(prompt, system)
        except Exception as e:
            yield f"[Erreur streaming: {e}]"

    # ── Sérialisation ─────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "agent": self.name, "created": self.created,
            "n_actions": len(self.history),
            "memory_keys": list(self.memory.keys()),
        }

    def export_history(self) -> str:
        return json.dumps(self.history, ensure_ascii=False, indent=2)

    def get_last_actions(self, n: int = 5) -> list:
        return self.history[-n:]

    def clear_history(self):
        self.history = []

    def __repr__(self):
        return f"<{self.__class__.__name__} name='{self.name}' actions={len(self.history)}>"
