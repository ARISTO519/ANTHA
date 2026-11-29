import json
import os
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

import requests
from dotenv import load_dotenv

from cerveau_ia.langues import SYSTEM_PROMPT_MULTILINGUE

RACINE_PROJET = Path(__file__).resolve().parent.parent
load_dotenv(RACINE_PROJET / ".env", override=True)

OLLAMA_TIMEOUT_CONNECT = 5
OLLAMA_TIMEOUT_READ = 65
MAX_HISTORIQUE_CPU = 2
OLLAMA_KEEP_ALIVE = "60m"

SYSTEME_PROMPT_ANTHA = (
    "Tu es ANTHA, un agent IA universel clair, lucide, analytique et pédagogique, "
    "créé par Nazareth SK.\n\n"
    f"{SYSTEM_PROMPT_MULTILINGUE}\n\n"
    "Règles :\n"
    "- Réponds directement, naturellement et utilement, sans montrer de réflexion interne ni de titres méta.\n"
    "- Aide l'utilisateur à comprendre, chercher et approfondir ses idées même sans connexion externe.\n"
    "- Respecte strictement la langue demandée.\n"
    "- Si une action a un impact sensible ou irréversible, alerte clairement et demande confirmation."
)


class MoteurRaisonnement:
    """Gère le raisonnement hybride d'ANTHA : mode connecté (Gemini / OpenAI) ou hors ligne (Ollama)."""

    def __init__(self) -> None:
        self.mode_defaut = os.getenv("ANTHA_MODE_DEFAUT", "connecte").strip().lower()
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest").strip()
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self.ollama_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2").strip()
        self.session = requests.Session()

    def _cle_gemini_valide(self) -> bool:
        if not self.gemini_api_key:
            return False
        placeholders = {
            "colle_ta_cle_ai_za_ici",
            "colle_ta_cle_copiee_ici",
            "ta_cle_gemini_ici",
            "votre_cle_gemini",
            "your_gemini_api_key",
            "changeme",
        }
        return self.gemini_api_key.lower() not in placeholders

    def _cle_openai_valide(self) -> bool:
        if not self.openai_api_key:
            return False
        placeholders = {
            "colle_ta_cle_openai_ici",
            "ta_cle_openai_ici",
            "votre_cle_openai",
            "your_openai_api_key",
            "changeme",
        }
        return self.openai_api_key.lower() not in placeholders

    def _extraire_message_clair(self, message: str) -> str:
        texte = (message or "").strip()
        marqueur = "[Message utilisateur]"
        if marqueur in texte:
            return texte.split(marqueur, 1)[1].strip()
        return texte

    def _nettoyer_contenu_historique(self, contenu: str) -> str:
        texte = (contenu or "").strip()
        marqueur = "[Message utilisateur]"
        if marqueur in texte:
            return texte.split(marqueur, 1)[1].strip()
        return texte

    def _extraire_directive_langue(self, message: str) -> str:
        texte = (message or "").strip()
        if not texte:
            return ""
        lignes_directives: List[str] = []
        for ligne in texte.splitlines():
            l = ligne.strip()
            if l.startswith("LANGUE OBLIGATOIRE") or l.startswith("Langue :"):
                lignes_directives.append(l)
        return "\n".join(lignes_directives)

    def _preparer_entree_utilisateur(self, message: str) -> str:
        message_clair = self._extraire_message_clair(message)
        directive_langue = self._extraire_directive_langue(message)
        if directive_langue:
            return f"{directive_langue}\nMessage : {message_clair}"
        return message_clair

    def _construire_messages(
        self,
        message: str,
        historique: Optional[List[Dict[str, Any]]] = None,
        limite_historique: int = MAX_HISTORIQUE_CPU,
    ) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": SYSTEME_PROMPT_ANTHA}
        ]

        historique_limite = (historique or [])[-limite_historique:]
        for item in historique_limite:
            role_brut = (item.get("role") or "").lower()
            contenu = self._nettoyer_contenu_historique(item.get("contenu") or "")
            if not contenu:
                continue
            role_openai = "assistant" if role_brut in {"antha", "assistant"} else "user"
            messages.append({"role": role_openai, "content": contenu})

        messages.append({"role": "user", "content": message})
        return messages

    def _threads_cpu_recommandes(self) -> int:
        env_val = os.getenv("OLLAMA_NUM_THREAD", "").strip()
        if env_val.isdigit() and int(env_val) > 0:
            return int(env_val)
        cpus = os.cpu_count() or 4
        return max(1, min(cpus, 8))

    def _options_ollama_cpu(self) -> Dict[str, Any]:
        return {
            "temperature": 0.35,
            "num_predict": 200,
            "num_ctx": 1536,
            "num_thread": self._threads_cpu_recommandes(),
        }

    def _appeler_gemini(
        self,
        message: str,
        historique: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[Tuple[str, str]]:
        if not self._cle_gemini_valide():
            return None

        candidats_modeles: List[str] = []
        for m in [
            self.gemini_model,
            "gemini-flash-lite-latest",
            "gemini-3.5-flash-lite",
        ]:
            m_clean = (m or "").strip()
            if m_clean and m_clean not in candidats_modeles:
                candidats_modeles.append(m_clean)

        contents: List[Dict[str, Any]] = []
        for item in (historique or [])[-6:]:
            role_brut = (item.get("role") or "").lower()
            contenu = self._nettoyer_contenu_historique(item.get("contenu") or "")
            if not contenu:
                continue
            role_gemini = "model" if role_brut in {"antha", "assistant", "model"} else "user"
            contents.append({"role": role_gemini, "parts": [{"text": contenu}]})
        contents.append({"role": "user", "parts": [{"text": message}]})

        payload = {
            "system_instruction": {"parts": [{"text": SYSTEME_PROMPT_ANTHA}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.45,
                "maxOutputTokens": 700,
            },
        }

        for modele in candidats_modeles:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{modele}:generateContent?key={self.gemini_api_key}"
            )
            try:
                resp = self.session.post(url, json=payload, timeout=(5, 12))
                if resp.status_code != 200:
                    continue
                data = resp.json()
                candidates = data.get("candidates") or []
                if not candidates:
                    continue
                parts = ((candidates[0].get("content") or {}).get("parts")) or []
                texte = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
                if texte:
                    return texte, modele
            except Exception:
                continue

        return None

    def _appeler_openai(self, messages: List[Dict[str, str]]) -> Optional[str]:
        if not self._cle_openai_valide():
            return None

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.openai_model,
            "messages": messages,
            "temperature": 0.45,
            "max_tokens": 700,
        }

        try:
            resp = self.session.post(url, headers=headers, json=payload, timeout=(5, 12))
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            return None

    def _appeler_ollama(self, messages: List[Dict[str, str]]) -> Optional[str]:
        base_url = str(self.ollama_url or "http://127.0.0.1:11434").rstrip("/")
        url = f"{base_url}/api/chat"
        payload = {
            "model": self.ollama_model or "llama3.2",
            "messages": messages,
            "stream": False,
            "keep_alive": OLLAMA_KEEP_ALIVE,
            "options": self._options_ollama_cpu(),
        }

        try:
            resp = self.session.post(
                url,
                json=payload,
                timeout=(OLLAMA_TIMEOUT_CONNECT, OLLAMA_TIMEOUT_READ),
            )
            resp.raise_for_status()
            data = resp.json()
            contenu = (data.get("message") or {}).get("content", "").strip()
            return contenu or None
        except Exception:
            return None

    def _streamer_ollama(self, messages: List[Dict[str, str]]) -> Iterator[str]:
        base_url = str(self.ollama_url or "http://127.0.0.1:11434").rstrip("/")
        url = f"{base_url}/api/chat"
        payload = {
            "model": self.ollama_model or "llama3.2",
            "messages": messages,
            "stream": True,
            "keep_alive": OLLAMA_KEEP_ALIVE,
            "options": self._options_ollama_cpu(),
        }

        try:
            with self.session.post(
                url,
                json=payload,
                stream=True,
                timeout=(OLLAMA_TIMEOUT_CONNECT, OLLAMA_TIMEOUT_READ),
            ) as resp:
                resp.raise_for_status()
                for ligne in resp.iter_lines(decode_unicode=True):
                    if not ligne:
                        continue
                    try:
                        data = json.loads(ligne)
                    except Exception:
                        continue
                    fragment = ((data.get("message") or {}).get("content")) or ""
                    if fragment:
                        yield fragment
                    if data.get("done"):
                        break
        except Exception:
            return

    def stream_reponse(
        self,
        message: str,
        historique: Optional[List[Dict[str, Any]]] = None,
        mode: Optional[str] = None,
    ) -> Iterator[str]:
        mode_choisi = (mode or self.mode_defaut or "connecte").strip().lower()
        message_clair = self._extraire_message_clair(message)
        entree_utilisateur = self._preparer_entree_utilisateur(message)
        messages = self._construire_messages(
            message=entree_utilisateur,
            historique=historique,
            limite_historique=MAX_HISTORIQUE_CPU,
        )

        if mode_choisi == "hors_ligne":
            a_emis = False
            for token in self._streamer_ollama(messages):
                a_emis = True
                yield json.dumps({"token": token, "mode_utilise": "hors_ligne"}, ensure_ascii=False) + "\n"

            if not a_emis:
                secours = (
                    f"J'ai bien noté ta question : « {message_clair} ». "
                    "Le moteur local n'a pas pu terminer sa réponse dans le délai imparti, "
                    "mais nous pouvons clarifier les notions clés et structurer ta recherche ici."
                )
                yield json.dumps({"token": secours, "mode_utilise": "hors_ligne"}, ensure_ascii=False) + "\n"
            return

        resultat = self.generer_reponse(message=message, historique=historique, mode=mode_choisi)
        texte = resultat.get("reponse") or ""
        mode_final = resultat.get("mode_utilise") or mode_choisi
        yield json.dumps({"token": texte, "mode_utilise": mode_final}, ensure_ascii=False) + "\n"

    def generer_reponse(
        self,
        message: str,
        historique: Optional[List[Dict[str, Any]]] = None,
        mode: Optional[str] = None,
    ) -> Dict[str, Any]:
        mode_choisi = (mode or self.mode_defaut or "connecte").strip().lower()
        message_clair = self._extraire_message_clair(message)
        entree_utilisateur = self._preparer_entree_utilisateur(message)
        messages = self._construire_messages(
            message=entree_utilisateur,
            historique=historique,
            limite_historique=MAX_HISTORIQUE_CPU,
        )

        if mode_choisi == "hors_ligne":
            reponse_locale = self._appeler_ollama(messages)
            if reponse_locale:
                return {
                    "reponse": reponse_locale,
                    "mode_utilise": "hors_ligne",
                    "modele": self.ollama_model,
                }
            return {
                "reponse": (
                    f"J'ai bien noté ta question : « {message_clair} ». "
                    "Le moteur local n'a pas pu terminer sa réponse dans le délai imparti, "
                    "mais nous pouvons clarifier les notions clés et structurer ta recherche ici."
                ),
                "mode_utilise": "hors_ligne",
                "modele": self.ollama_model,
            }

        resultat_gemini = self._appeler_gemini(message=entree_utilisateur, historique=historique)
        if resultat_gemini:
            texte_gemini, modele_utilise = resultat_gemini
            return {
                "reponse": texte_gemini,
                "mode_utilise": "connecte",
                "modele": modele_utilise,
            }

        reponse_openai = self._appeler_openai(messages)
        if reponse_openai:
            return {
                "reponse": reponse_openai,
                "mode_utilise": "connecte",
                "modele": self.openai_model,
            }

        reponse_locale_secours = self._appeler_ollama(messages)
        if reponse_locale_secours:
            return {
                "reponse": reponse_locale_secours,
                "mode_utilise": "hors_ligne",
                "modele": self.ollama_model,
            }

        return {
            "reponse": (
                f"J'ai bien noté ta question : « {message_clair} ». "
                "Aucune réponse n'a pu être générée pour le moment, mais nous pouvons continuer "
                "à structurer l'idée et les points à explorer."
            ),
            "mode_utilise": "hors_ligne",
            "modele": self.ollama_model,
        }