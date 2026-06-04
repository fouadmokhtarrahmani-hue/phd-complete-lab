"""
llm/ollama_client.py — Client LLM Ollama — v3.0
================================================
Corrections :
  • list_models() : une seule version propre sans duplication
  • generate()    : try/except correctement indenté
  • set_model()   : changement de modèle immédiat et persistant
  • pull_model()  : téléchargement depuis le registre Ollama
  • Sélection libre depuis l'interface Streamlit
"""
import json
import time
from typing import Generator, List, Optional

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False


class OllamaClient:

    DOMAIN_SYSTEM = (
        "Tu es un assistant de recherche doctoral expert en mécanique de la rupture, "
        "matériaux composites (CFRP/GFRP/hybrides), XFEM et Machine Learning. "
        "Tu réponds en français de façon précise et scientifique."
    )

    def __init__(self, base_url: str = "http://localhost:11434",
                 model: str = "llama3", temperature: float = 0.3,
                 max_tokens: int = 2048):
        self.base_url      = base_url.rstrip("/")
        self.model         = model
        self.temperature   = temperature
        self.max_tokens    = max_tokens
        self._server_up    = None
        self._model_ready  = None
        self._models_cache = []
        self._last_check   = 0
        self._CACHE_TTL    = 30

    # ── État ──────────────────────────────────────────────────────────
    def _refresh_if_needed(self):
        if time.time() - self._last_check > self._CACHE_TTL:
            self._server_up   = None
            self._model_ready = None

    def server_is_up(self) -> bool:
        self._refresh_if_needed()
        if self._server_up is not None:
            return self._server_up
        if not REQUESTS_OK:
            self._server_up = False
            return False
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=3)
            self._server_up = (r.status_code == 200)
            if self._server_up:
                self._models_cache = [
                    m["name"] for m in r.json().get("models", [])
                ]
        except Exception:
            self._server_up = False
        self._last_check = time.time()
        return self._server_up

    def model_is_available(self) -> bool:
        if not self.server_is_up():
            return False
        if self._model_ready is not None:
            return self._model_ready
        model_base = self.model.split(":")[0].lower()
        self._model_ready = any(
            m.split(":")[0].lower() == model_base
            for m in self._models_cache
        )
        return self._model_ready

    def is_available(self) -> bool:
        return self.model_is_available()

    def list_models(self) -> List[str]:
        """Retourne la liste complète des modèles installés dans Ollama."""
        if not REQUESTS_OK:
            return []
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=10)
            r.raise_for_status()
            self._models_cache = [
                m["name"] for m in r.json().get("models", [])
            ]
            return self._models_cache
        except Exception:
            return self._models_cache

    def set_model(self, model_name: str):
        """Change le modèle actif — réinitialise le cache d'état."""
        self.model        = model_name
        self._model_ready = None
        self._server_up   = None
        self._last_check  = 0

    def pull_model(self, model_name: str) -> bool:
        """Télécharge un modèle depuis le registre Ollama."""
        if not REQUESTS_OK:
            return False
        try:
            r = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                timeout=3600
            )
            r.raise_for_status()
            return True
        except Exception:
            return False

    def status(self) -> dict:
        up  = self.server_is_up()
        rdy = self.model_is_available() if up else False
        return {
            "server_up":        up,
            "model_available":  rdy,
            "model":            self.model,
            "installed_models": self._models_cache,
            "base_url":         self.base_url,
        }

    def get_install_instructions(self) -> str:
        if not self.server_is_up():
            return (
                "**Ollama non démarré.**\n"
                "1. Installez Ollama : https://ollama.ai\n"
                "2. Lancez : `ollama serve`\n"
                f"3. Installez le modèle : `ollama pull {self.model}`"
            )
        installed = ", ".join(self._models_cache) or "aucun"
        return (
            f"**Ollama démarré** mais `{self.model}` n'est pas installé.\n"
            f"Installez-le : `ollama pull {self.model}`\n\n"
            f"Modèles disponibles : {installed}"
        )

    # ── Génération ────────────────────────────────────────────────────
    def generate(self, prompt: str, system: str = "",
                 temperature: Optional[float] = None) -> str:
        """Génération complète avec gestion d'erreur robuste."""
        if not self.is_available():
            return self._offline_response(prompt)
        payload = {
            "model":  self.model,
            "prompt": prompt,
            "system": system or self.DOMAIN_SYSTEM,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": self.max_tokens,
            },
        }
        try:
            r = requests.post(
                f"{self.base_url}/api/generate",
                json=payload, timeout=180
            )
            if r.status_code == 404:
                self._model_ready = False
                self._server_up   = None
                return self._offline_response(prompt)
            r.raise_for_status()
            return r.json().get("response", "")
        except requests.exceptions.HTTPError:
            self._model_ready = False
            return self._offline_response(prompt)
        except requests.exceptions.ConnectionError:
            self._server_up   = False
            self._model_ready = False
            return self._offline_response(prompt)
        except Exception as e:
            return f"[Erreur inattendue : {type(e).__name__}]"

    def generate_stream(self, prompt: str,
                        system: str = "") -> Generator[str, None, None]:
        """Streaming avec fallback propre."""
        if not self.is_available():
            yield self._offline_response(prompt)
            return
        payload = {
            "model":  self.model,
            "prompt": prompt,
            "system": system or self.DOMAIN_SYSTEM,
            "stream": True,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }
        try:
            with requests.post(
                f"{self.base_url}/api/generate",
                json=payload, stream=True, timeout=180
            ) as r:
                if r.status_code == 404:
                    self._model_ready = False
                    yield self._offline_response(prompt)
                    return
                for line in r.iter_lines():
                    if line:
                        chunk = json.loads(line)
                        if "response" in chunk:
                            yield chunk["response"]
                        if chunk.get("done", False):
                            break
        except Exception:
            yield self._offline_response(prompt)

    def chat(self, messages: List[dict], system: str = "") -> str:
        """Chat multi-tours."""
        if not self.is_available():
            last = messages[-1].get("content", "") if messages else ""
            return self._offline_response(last)
        full_messages = messages
        if system:
            full_messages = [{"role": "system", "content": system}] + messages
        payload = {
            "model":    self.model,
            "messages": full_messages,
            "stream":   False,
            "options":  {"temperature": self.temperature},
        }
        try:
            r = requests.post(
                f"{self.base_url}/api/chat",
                json=payload, timeout=180
            )
            if r.status_code == 404:
                self._model_ready = False
                last = messages[-1].get("content", "") if messages else ""
                return self._offline_response(last)
            r.raise_for_status()
            return r.json().get("message", {}).get("content", "")
        except Exception:
            last = messages[-1].get("content", "") if messages else ""
            return self._offline_response(last)

    def embed(self, text: str) -> List[float]:
        """Embedding vectoriel."""
        if not self.is_available():
            return []
        try:
            r = requests.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.model, "prompt": text},
                timeout=60
            )
            if r.status_code == 404:
                self._model_ready = False
                return []
            r.raise_for_status()
            return r.json().get("embedding", [])
        except Exception:
            return []

    # ── Méthodes spécialisées ─────────────────────────────────────────
    def explain_crack(self, material: str, prediction: dict) -> str:
        cls  = prediction.get("label", "N/A")
        conf = prediction.get("confidence", 0)
        ki   = prediction.get("K_I", "N/A")
        hi   = prediction.get("hashin", "N/A")
        return self.generate(
            f"Explique physiquement : matériau {material}, classe '{cls}' "
            f"(confiance {conf:.1%}), K_I={ki} MPa√m, Hashin={hi}. "
            "Réponse en 3-4 phrases techniques."
        )

    def generate_hypothesis(self, topic: str, context: str = "") -> str:
        ctx = f"Contexte : {context}" if context else ""
        return self.generate(
            f"Génère 3 hypothèses de recherche innovantes sur '{topic}'. {ctx} "
            "Pour chaque : formulation, justification physique, méthode de validation."
        )

    def summarize_paper(self, title: str, abstract: str) -> str:
        return self.generate(
            f"Résume en 3 points clés pour un chercheur en mécanique des composites :\n"
            f"Titre : {title}\nRésumé : {abstract}"
        )

    # ── Fallback hors-ligne ───────────────────────────────────────────
    def _offline_response(self, prompt: str) -> str:
        p  = prompt.lower()
        st = self.status()

        if not st["server_up"]:
            hint = "💡 Démarrez Ollama : `ollama serve`"
        elif not st["model_available"]:
            installed = ", ".join(st["installed_models"]) or "aucun"
            hint = (
                f"💡 Changez de modèle dans la sidebar ou installez : "
                f"`ollama pull {self.model}`\n"
                f"   Modèles installés : {installed}"
            )
        else:
            hint = "💡 Reconnectez-vous à Ollama."

        if any(k in p for k in ["composite", "cfrp", "gfrp", "délaminage", "hashin"]):
            base = (
                "Les composites CFRP présentent une anisotropie marquée. "
                "Le critère de Hashin (1980) distingue rupture fibre et matrice. "
                "Le délaminage est gouverné par G_Ic et G_IIc."
            )
        elif any(k in p for k in ["fissure", "crack", "xfem", "k_i", "propagation", "paris"]):
            base = (
                "La propagation de fissure suit la loi de Paris : da/dN = C·ΔK^m. "
                "Pour CFRP : m≈3.5, C≈5×10⁻¹². "
                "K_I est calculé selon ASTM E399."
            )
        elif any(k in p for k in ["hypothèse", "recherche", "gap", "littérature"]):
            base = (
                "H1 : PINN + Puck → délaminage >97% CFRP.\n"
                "H2 : LSTM XFEM → rupture 15 cycles à l'avance.\n"
                "H3 : Transfer learning acier→CFRP → −60% simulations."
            )
        else:
            base = (
                "PhD Complete Lab fonctionne en mode hors-ligne. "
                "ML, simulation et analyse disponibles sans LLM."
            )

        return f"[Mode hors-ligne]\n\n{base}\n\n{hint}"
