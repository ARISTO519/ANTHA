import time
from typing import Any, Dict, List

import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.15

RACCOURCIS_AUTORISES: Dict[str, List[str]] = {
    "copier": ["ctrl", "c"],
    "coller": ["ctrl", "v"],
    "couper": ["ctrl", "x"],
    "enregistrer": ["ctrl", "s"],
    "annuler": ["ctrl", "z"],
    "selectionner_tout": ["ctrl", "a"],
    "changer_fenetre": ["alt", "tab"],
}


class ControleSaisieWindows:
    """Exécute des actions clavier et souris encadrées sur Windows."""

    def taper_texte(self, texte: str, delai_initial: float = 0.3) -> Dict[str, Any]:
        propre = texte or ""
        if not propre:
            return {"statut": "erreur", "detail": "Aucun texte à saisir."}
        time.sleep(max(0.0, min(delai_initial, 2.0)))
        pyautogui.write(propre, interval=0.02)
        return {"statut": "ok", "detail": f"Texte saisi ({len(propre)} caractères)."}

    def executer_raccourci(self, nom_raccourci: str, delai_initial: float = 0.2) -> Dict[str, Any]:
        cle = (nom_raccourci or "").strip().lower()
        touches = RACCOURCIS_AUTORISES.get(cle)
        if not touches:
            return {
                "statut": "refuse",
                "detail": f"Raccourci non autorisé : « {nom_raccourci} ».",
            }
        time.sleep(max(0.0, min(delai_initial, 2.0)))
        pyautogui.hotkey(*touches)
        return {
            "statut": "ok",
            "detail": f"Raccourci exécuté : {cle} ({'+'.join(touches)}).",
        }

    def cliquer_position(self, x: int, y: int, bouton: str = "left") -> Dict[str, Any]:
        largeur, hauteur = pyautogui.size()
        if not (0 <= x < largeur and 0 <= y < hauteur):
            return {
                "statut": "refuse",
                "detail": f"Coordonnées hors écran : ({x}, {y}).",
            }
        pyautogui.click(x=x, y=y, button=bouton)
        return {"statut": "ok", "detail": f"Clic ({bouton}) effectué en ({x}, {y})."}