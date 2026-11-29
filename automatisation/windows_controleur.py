from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Dépendances optionnelles Windows
try:
    import pythoncom  # type: ignore
    import win32com.client  # type: ignore
    HAS_WIN32COM = True
except Exception:
    pythoncom = None
    win32com = None
    HAS_WIN32COM = False

try:
    import pyautogui  # type: ignore
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.25
    HAS_PYAUTOGUI = True
except Exception:
    pyautogui = None
    HAS_PYAUTOGUI = False


BASE_PROJET = Path(__file__).resolve().parent.parent
WORKSPACE_DEFAUT = Path(
    os.getenv("ANTHA_WORKSPACE", str(BASE_PROJET / "espace_travail_antha"))
).resolve()

# Applications connues (sécurisées / courantes sur Windows)
APPS_AUTORISEES: Dict[str, List[str]] = {
    "word": ["start", "winword"],
    "winword": ["start", "winword"],
    "excel": ["start", "excel"],
    "navigateur": ["start", "msedge"],
    "edge": ["start", "msedge"],
    "chrome": ["start", "chrome"],
    "explorateur": ["explorer.exe"],
    "bloc-notes": ["notepad.exe"],
    "notepad": ["notepad.exe"],
    "calculatrice": ["calc.exe"],
}

ACTIONS_SENSIBLES = {
    "supprimer_fichier",
    "supprimer_dossier",
    "fermer_application_forcee",
    "executer_commande_shell",
    "taper_texte_clavier",
}

MAX_LONGUEUR_TEXTE_CLAVIER = 1000


class WindowsControleur:
    """Contrôleur d'actions locales sur Windows pour ANTHA."""

    def __init__(self, workspace: Optional[Path] = None) -> None:
        self.workspace = (workspace or WORKSPACE_DEFAUT).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.journal: List[Dict[str, Any]] = []

    def _log(self, action: str, statut: str, detail: str) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "action": action,
            "statut": statut,
            "detail": detail,
        }
        self.journal.append(entry)
        return entry

    def _resoudre_chemin_securise(self, chemin_relatif_ou_absolu: str) -> Path:
        """
        Résout un chemin en restant dans le workspace ANTHA par défaut.
        Empêche la traversée de répertoire ('..') hors périmètre.
        """
        brut = (chemin_relatif_ou_absolu or "").strip()
        if not brut:
            raise ValueError("Chemin vide interdit.")

        candidat = Path(brut)
        if candidat.is_absolute():
            cible = candidat.resolve()
        else:
            cible = (self.workspace / candidat).resolve()

        if cible != self.workspace and self.workspace not in cible.parents:
            raise PermissionError(
                f"Accès refusé hors de l'espace autorisé ({self.workspace}) : {cible}"
            )
        return cible

    def est_action_sensible(self, action: str) -> bool:
        return (action or "").strip().lower() in ACTIONS_SENSIBLES

    def ouvrir_application(self, nom_app: str, url_ou_arg: Optional[str] = None) -> Dict[str, Any]:
        cle = (nom_app or "").strip().lower()
        if cle not in APPS_AUTORISEES:
            return self._log(
                "ouvrir_application",
                "refuse",
                f"Application non référencée ou non autorisée : '{nom_app}'.",
            )

        try:
            cmd_base = APPS_AUTORISEES[cle]
            if cmd_base[0] == "start":
                args = ["cmd", "/c", "start", "", cmd_base[1]]
                if url_ou_arg:
                    args.append(url_ou_arg)
                subprocess.Popen(args, shell=False)
            else:
                args = list(cmd_base)
                if url_ou_arg:
                    args.append(url_ou_arg)
                subprocess.Popen(args, shell=False)

            detail = f"Application '{cle}' lancée" + (f" ({url_ou_arg})" if url_ou_arg else "")
            return self._log("ouvrir_application", "ok", detail)
        except Exception as exc:
            return self._log("ouvrir_application", "erreur", f"Échec lancement '{cle}' : {exc}")

    def creer_dossier(self, nom_dossier: str) -> Dict[str, Any]:
        try:
            cible = self._resoudre_chemin_securise(nom_dossier)
            cible.mkdir(parents=True, exist_ok=True)
            return self._log("creer_dossier", "ok", f"Dossier prêt : {cible}")
        except Exception as exc:
            return self._log("creer_dossier", "erreur", str(exc))

    def copier_fichier(self, source: str, destination: str) -> Dict[str, Any]:
        try:
            src = self._resoudre_chemin_securise(source)
            dst = self._resoudre_chemin_securise(destination)

            if not src.exists() or not src.is_file():
                return self._log("copier_fichier", "erreur", f"Fichier source introuvable : {src}")

            if dst.is_dir() or str(destination).endswith(("/", "\\")):
                dst.mkdir(parents=True, exist_ok=True)
                dst_final = dst / src.name
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst_final = dst

            shutil.copy2(src, dst_final)
            return self._log("copier_fichier", "ok", f"Copié '{src.name}' vers '{dst_final}'")
        except Exception as exc:
            return self._log("copier_fichier", "erreur", str(exc))

    def deplacer_fichier(self, source: str, destination: str) -> Dict[str, Any]:
        try:
            src = self._resoudre_chemin_securise(source)
            dst = self._resoudre_chemin_securise(destination)

            if not src.exists() or not src.is_file():
                return self._log("deplacer_fichier", "erreur", f"Fichier source introuvable : {src}")

            if dst.is_dir() or str(destination).endswith(("/", "\\")):
                dst.mkdir(parents=True, exist_ok=True)
                dst_final = dst / src.name
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst_final = dst

            shutil.move(str(src), str(dst_final))
            return self._log("deplacer_fichier", "ok", f"Déplacé '{src.name}' vers '{dst_final}'")
        except Exception as exc:
            return self._log("deplacer_fichier", "erreur", str(exc))

    def creer_document_word(
        self,
        nom_fichier: str,
        contenu_texte: str,
        ouvrir_apres: bool = False,
    ) -> Dict[str, Any]:
        """Crée un document .docx via Microsoft Word (COM) si disponible, sinon repli .txt."""
        com_initialise = False
        word = None
        doc = None
        try:
            cible = self._resoudre_chemin_securise(nom_fichier)
            if cible.suffix.lower() != ".docx":
                cible = cible.with_suffix(".docx")
            cible.parent.mkdir(parents=True, exist_ok=True)

            if not HAS_WIN32COM or win32com is None:
                secours = cible.with_suffix(".txt")
                secours.write_text(contenu_texte or "", encoding="utf-8")
                return self._log(
                    "creer_document_word",
                    "ok_repli",
                    f"pywin32 indisponible : texte enregistré dans '{secours}'.",
                )

            if pythoncom is not None:
                pythoncom.CoInitialize()
                com_initialise = True

            word = win32com.client.Dispatch("Word.Application")
            word.Visible = bool(ouvrir_apres)
            doc = word.Documents.Add()
            for paragraphe in (contenu_texte or "").split("\n"):
                doc.Range().InsertAfter(paragraphe + "\n")
            doc.SaveAs(str(cible))
            if not ouvrir_apres:
                doc.Close(False)
                word.Quit()

            return self._log("creer_document_word", "ok", f"Document Word créé : {cible}")
        except Exception as exc:
            try:
                if doc is not None and not ouvrir_apres:
                    doc.Close(False)
                if word is not None and not ouvrir_apres:
                    word.Quit()
            except Exception:
                pass
            return self._log("creer_document_word", "erreur", f"Erreur Word : {exc}")
        finally:
            if com_initialise and pythoncom is not None:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

    def creer_classeur_excel(
        self,
        nom_fichier: str,
        lignes: List[List[Any]],
        ouvrir_apres: bool = False,
    ) -> Dict[str, Any]:
        """Crée un classeur .xlsx via Microsoft Excel (COM) si disponible, sinon repli .csv."""
        com_initialise = False
        excel = None
        wb = None
        try:
            cible = self._resoudre_chemin_securise(nom_fichier)
            if cible.suffix.lower() != ".xlsx":
                cible = cible.with_suffix(".xlsx")
            cible.parent.mkdir(parents=True, exist_ok=True)

            if not HAS_WIN32COM or win32com is None:
                secours = cible.with_suffix(".csv")
                lignes_csv = [
                    ";".join(str(cell).replace(";", ",") for cell in row)
                    for row in (lignes or [])
                ]
                secours.write_text("\n".join(lignes_csv), encoding="utf-8")
                return self._log(
                    "creer_classeur_excel",
                    "ok_repli",
                    f"pywin32 indisponible : données enregistrées dans '{secours}'.",
                )

            if pythoncom is not None:
                pythoncom.CoInitialize()
                com_initialise = True

            excel = win32com.client.Dispatch("Excel.Application")
            excel.Visible = bool(ouvrir_apres)
            wb = excel.Workbooks.Add()
            ws = wb.ActiveSheet
            for r_idx, row in enumerate(lignes or [], start=1):
                for c_idx, val in enumerate(row, start=1):
                    ws.Cells(r_idx, c_idx).Value = val
            wb.SaveAs(str(cible))
            if not ouvrir_apres:
                wb.Close(False)
                excel.Quit()

            return self._log("creer_classeur_excel", "ok", f"Classeur Excel créé : {cible}")
        except Exception as exc:
            try:
                if wb is not None and not ouvrir_apres:
                    wb.Close(False)
                if excel is not None and not ouvrir_apres:
                    excel.Quit()
            except Exception:
                pass
            return self._log("creer_classeur_excel", "erreur", f"Erreur Excel : {exc}")
        finally:
            if com_initialise and pythoncom is not None:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

    def taper_texte_clavier(self, texte: str, confirme: bool = False) -> Dict[str, Any]:
        """Saisie clavier contrôlée via PyAutoGUI (nécessite confirmation explicite)."""
        if not confirme:
            return self._log(
                "taper_texte_clavier",
                "confirmation_requise",
                "Saisie clavier bloquée : confirmation explicite (confirme=True) requise.",
            )

        if not HAS_PYAUTOGUI or pyautogui is None:
            return self._log("taper_texte_clavier", "indisponible", "pyautogui n'est pas installé.")

        texte_nettoye = (texte or "")[:MAX_LONGUEUR_TEXTE_CLAVIER]
        if not texte_nettoye.strip():
            return self._log("taper_texte_clavier", "erreur", "Aucun texte à saisir.")

        # On ne laisse pyautogui.write() envoyer directement des caractères non-ASCII
        # qui peuvent provoquer des erreurs ou des caractères inattendus selon le clavier.
        texte_ascii = texte_nettoye.encode("ascii", errors="ignore").decode("ascii")
        if not texte_ascii.strip():
            return self._log(
                "taper_texte_clavier",
                "refuse",
                "Texte non-ASCII ignoré pour éviter des frappes imprévisibles au clavier.",
            )

        try:
            pyautogui.write(texte_ascii, interval=0.02)
            return self._log(
                "taper_texte_clavier",
                "ok",
                f"Texte saisi au clavier ({len(texte_ascii)} caractères).",
            )
        except Exception as exc:
            return self._log("taper_texte_clavier", "erreur", str(exc))