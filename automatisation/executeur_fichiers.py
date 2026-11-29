import os
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

RACINE_PROJET = Path(__file__).resolve().parent.parent
load_dotenv(RACINE_PROJET / ".env")


@dataclass
class ResultatExecution:
    succes: bool
    action: str
    details: str
    elements_touches: List[str]


def _slugifier(texte: str, max_len: int = 32) -> str:
    base = (texte or "").strip().lower()
    base = re.sub(r"[^a-z0-9]+", "_", base).strip("_")
    return (base[:max_len].strip("_")) or "objectif"


class ExecuteurFichiers:
    """Exécute des opérations contrôlées sur fichiers et dossiers dans l'espace ANTHA."""

    def __init__(self, racine_bac_a_sable: Optional[Path] = None) -> None:
        config_dir = os.getenv("ANTHA_WORKSPACE", "").strip()
        base = racine_bac_a_sable or (
            Path(config_dir) if config_dir else RACINE_PROJET / "espace_travail_antha"
        )
        self.bac_a_sable = base.resolve()
        self.bac_a_sable.mkdir(parents=True, exist_ok=True)

    def _resoudre_chemin_sur(self, chemin_relatif: str) -> Path:
        nettoye = (chemin_relatif or "").strip().lstrip("/\\")
        if not nettoye or nettoye == ".":
            return self.bac_a_sable
        candidat = Path(nettoye)
        if candidat.is_absolute():
            raise PermissionError(
                f"Chemin absolu interdit hors de l'espace de travail ANTHA : {chemin_relatif}"
            )
        cible = (self.bac_a_sable / candidat).resolve()
        if cible != self.bac_a_sable and self.bac_a_sable not in cible.parents:
            raise PermissionError(
                f"Accès refusé hors de l'espace de travail ANTHA : {chemin_relatif}"
            )
        return cible

    def creer_dossier(self, chemin_relatif: str) -> ResultatExecution:
        try:
            cible = self._resoudre_chemin_sur(chemin_relatif)
            cible.mkdir(parents=True, exist_ok=True)
            rel = "." if cible == self.bac_a_sable else str(cible.relative_to(self.bac_a_sable))
            return ResultatExecution(
                succes=True,
                action="creer_dossier",
                details=f"Dossier prêt dans l'espace ANTHA : {rel}",
                elements_touches=[] if rel == "." else [rel],
            )
        except Exception as exc:
            return ResultatExecution(
                succes=False,
                action="creer_dossier",
                details=str(exc),
                elements_touches=[],
            )

    def ecrire_rapport(self, chemin_relatif: str, contenu: str) -> ResultatExecution:
        try:
            cible = self._resoudre_chemin_sur(chemin_relatif)
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_text(contenu, encoding="utf-8")
            rel = str(cible.relative_to(self.bac_a_sable))
            return ResultatExecution(
                succes=True,
                action="ecrire_rapport",
                details=f"Fichier enregistré ({len(contenu)} caractères) : {rel}",
                elements_touches=[rel],
            )
        except Exception as exc:
            return ResultatExecution(
                succes=False,
                action="ecrire_rapport",
                details=str(exc),
                elements_touches=[],
            )

    def lister_espace(self, sous_dossier: str = "") -> ResultatExecution:
        try:
            cible = self._resoudre_chemin_sur(sous_dossier)
            if not cible.exists():
                return ResultatExecution(
                    succes=True,
                    action="lister_espace",
                    details="Aucun élément présent (dossier inexistant).",
                    elements_touches=[],
                )
            elements = sorted(
                str(p.relative_to(self.bac_a_sable)) for p in cible.rglob("*")
            )
            return ResultatExecution(
                succes=True,
                action="lister_espace",
                details=f"{len(elements)} élément(s) trouvé(s).",
                elements_touches=elements,
            )
        except Exception as exc:
            return ResultatExecution(
                succes=False,
                action="lister_espace",
                details=str(exc),
                elements_touches=[],
            )

    def executer_etape_plan(
        self,
        etape: Dict[str, Any],
        objectif_global: str,
    ) -> ResultatExecution:
        """Traduit une étape de plan en action concrète dans l'espace de travail."""
        action = (etape.get("action") or "").strip().lower()
        titre = (etape.get("titre") or "Étape").strip()
        cible = (etape.get("cible") or "espace_travail").strip()
        num = etape.get("etape", "?")
        slug = _slugifier(objectif_global)
        horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if any(mot in action for mot in ("dossier", "organiser", "espace", "creer_dossier", "trier")):
            nom_dossier = f"dossiers/{slug}_etape_{num}"
            return self.creer_dossier(nom_dossier)

        if any(mot in action for mot in ("rapport", "synthese", "rendre_compte", "ecrire", "doc")):
            nom_fichier = f"rapports/{slug}_etape_{num}_synthese.md"
            texte = (
                f"# Synthèse ANTHA — Étape {num}\n\n"
                f"- **Date** : {horodatage}\n"
                f"- **Objectif** : {objectif_global}\n"
                f"- **Étape** : {titre}\n"
                f"- **Action** : {action}\n"
                f"- **Cible** : {cible}\n"
            )
            return self.ecrire_rapport(nom_fichier, texte)

        nom_note = f"journal/{slug}_etape_{num}.txt"
        note = (
            f"[{horodatage}] Étape {num} ({titre})\n"
            f"Action : {action}\n"
            f"Cible : {cible}\n"
            f"Objectif : {objectif_global}\n"
        )
        return self.ecrire_rapport(nom_note, note)