import json
import re
from typing import Any, Dict, List, Optional

from cerveau_ia.raisonnement import MoteurRaisonnement


class PlanificateurTaches:
    """Transforme un objectif utilisateur en liste d'étapes exécutables."""

    ALIASES_ACTIONS: Dict[str, str] = {
        "creer_fichier": "generer_rapport",
        "creer_rapport": "generer_rapport",
        "generer_fichier": "generer_rapport",
        "rediger_rapport": "generer_rapport",
        "ranger_dossier": "trier_dossier",
        "organiser_dossier": "trier_dossier",
        "trier_fichiers": "trier_dossier",
        "creer_repertoire": "creer_dossier",
        "analyser": "analyser_objectif",
        "verifier": "verifier_resultat",
    }

    def __init__(self, moteur: Optional[MoteurRaisonnement] = None) -> None:
        self.moteur = moteur or MoteurRaisonnement()

    def generer_plan(
        self,
        objectif: str,
        mode: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retourne une liste d'étapes : [{'etape': 1, 'titre': ..., 'action': ..., 'cible': ...}, ...]."""
        objectif_propre = (objectif or "").strip()
        if not objectif_propre:
            return self._plan_repli("objectif_vide")

        prompt = (
            "Découpe l'objectif suivant en un plan d'exécution concret (entre 2 et 5 étapes maximum). "
            "Privilégie des actions claires, réalistes et vérifiables. "
            "Réponds UNIQUEMENT avec un JSON valide sous forme de liste d'objets ayant les clés : "
            "'etape' (int), 'titre' (str), 'action' (str), 'cible' (str).\n"
            f"Objectif : {objectif_propre}"
        )

        resultat = self.moteur.generer_reponse(message=prompt, mode=mode)
        texte_brut = (resultat.get("reponse") or "").strip()

        etapes = self._extraire_json_etapes(texte_brut)
        if etapes:
            return etapes[:5]

        return self._plan_repli(objectif_propre)

    def _normaliser_action(self, action_brute: Any) -> str:
        propre = re.sub(r"\s+", "_", str(action_brute or "analyser_objectif").strip().lower())
        propre = re.sub(r"[^a-z0-9_]", "", propre) or "analyser_objectif"
        return self.ALIASES_ACTIONS.get(propre, propre)[:60]

    def _extraire_json_etapes(self, texte: str) -> List[Dict[str, Any]]:
        if not texte:
            return []

        texte_sans_fences = re.sub(r"```(?:json)?", "", texte, flags=re.IGNORECASE).replace("```", "").strip()
        debut = texte_sans_fences.find("[")
        if debut == -1:
            return []

        try:
            decoder = json.JSONDecoder()
            donnees, _ = decoder.raw_decode(texte_sans_fences[debut:])
            if not isinstance(donnees, list) or not donnees:
                return []

            etapes_propres: List[Dict[str, Any]] = []
            for idx, item in enumerate(donnees, start=1):
                if isinstance(item, dict):
                    titre = str(item.get("titre") or f"Étape {idx}").strip()
                    action = self._normaliser_action(item.get("action"))
                    cible = str(item.get("cible") or "espace_travail").strip()
                    etapes_propres.append(
                        {
                            "etape": idx,
                            "titre": titre[:120],
                            "action": action,
                            "cible": cible[:140],
                        }
                    )
            return etapes_propres
        except Exception:
            return []

    def _plan_repli(self, objectif: str) -> List[Dict[str, Any]]:
        cible_courte = objectif[:100].strip() or "objectif_antha"
        return [
            {
                "etape": 1,
                "titre": "Cadrage et structuration de l'objectif",
                "action": "analyser_objectif",
                "cible": cible_courte,
            },
            {
                "etape": 2,
                "titre": "Création du dossier et de la note de suivi",
                "action": "generer_rapport",
                "cible": "espace_travail_antha",
            },
            {
                "etape": 3,
                "titre": "Vérification du résultat et synthèse",
                "action": "verifier_resultat",
                "cible": "utilisateur",
            },
        ]