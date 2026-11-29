from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class RapportVerification:
    valide: bool
    score_confiance: float
    observations: List[str]


class VerificateurResultat:
    """Contrôle la qualité, la complétude et la sûreté d'un plan ou d'un résultat."""

    MARQUEURS_ECHEC = (
        "erreur",
        "échec",
        "echec",
        "impossible",
        "introuvable",
        "refusée",
        "refusee",
        "échoué",
        "echoue",
    )

    def verifier_plan(self, plan: List[Dict[str, Any]]) -> RapportVerification:
        observations: List[str] = []

        if not plan:
            return RapportVerification(
                valide=False,
                score_confiance=0.0,
                observations=["Le plan est vide : aucune étape à exécuter."],
            )

        for idx, etape in enumerate(plan, start=1):
            if not isinstance(etape, dict):
                observations.append(f"Étape {idx} invalide (format non dictionnaire).")
                continue
            titre = str(etape.get("titre") or "").strip()
            action = str(etape.get("action") or "").strip()
            cible = str(etape.get("cible") or "").strip()
            if not titre or not action:
                observations.append(f"Étape {idx} incomplète (titre ou action manquant).")
            if not cible:
                observations.append(f"Étape {idx} sans cible définie.")

        if observations:
            return RapportVerification(
                valide=False,
                score_confiance=0.4,
                observations=observations,
            )

        return RapportVerification(
            valide=True,
            score_confiance=0.95,
            observations=[f"Plan validé ({len(plan)} étape(s) cohérente(s))."],
        )

    def verifier_resultat(self, resultat_texte: str) -> RapportVerification:
        texte = (resultat_texte or "").strip()
        if not texte:
            return RapportVerification(
                valide=False,
                score_confiance=0.1,
                observations=["Le résultat produit est vide."],
            )

        if len(texte) < 5:
            return RapportVerification(
                valide=False,
                score_confiance=0.3,
                observations=["Le résultat est trop court pour être fiable."],
            )

        texte_min = texte.lower()
        if any(marqueur in texte_min for marqueur in self.MARQUEURS_ECHEC):
            return RapportVerification(
                valide=False,
                score_confiance=0.35,
                observations=["Un marqueur d'erreur ou d'échec a été détecté dans le résultat."],
            )

        return RapportVerification(
            valide=True,
            score_confiance=0.9,
            observations=["Résultat cohérent et exploitable."],
        )