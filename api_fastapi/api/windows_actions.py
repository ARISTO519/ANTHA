import csv
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

try:
    from automatisation.controle_saisie_windows import ControleSaisieWindows
except Exception:
    ControleSaisieWindows = None  # type: ignore[assignment,misc]

router = APIRouter(prefix="/api/windows", tags=["windows"])

# Si ce fichier est dans api_fastapi/api/, parent.parent.parent = racine ANTHA
RACINE_PROJET = Path(__file__).resolve().parent.parent.parent
ESPACE_TRAVAIL = (RACINE_PROJET / "espace_travail_antha").resolve()
ESPACE_TRAVAIL.mkdir(parents=True, exist_ok=True)

EXTENSIONS_CATEGORIES: Dict[str, tuple[str, ...]] = {
    "Documents": (".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".xlsx", ".xls", ".pptx", ".ppt"),
    "Tableurs_CSV": (".csv", ".tsv"),
    "Images": (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"),
    "Audio_Video": (".mp3", ".wav", ".ogg", ".m4a", ".mp4", ".mkv", ".avi", ".mov"),
    "Archives": (".zip", ".rar", ".7z", ".tar", ".gz"),
    "Code": (".py", ".php", ".js", ".ts", ".html", ".css", ".json", ".sql"),
}

CHEMINS_WORD = [
    r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE",
    r"C:\Program Files\Microsoft Office\Office16\WINWORD.EXE",
    r"C:\Program Files (x86)\Microsoft Office\Office16\WINWORD.EXE",
]

CHEMINS_EXCEL = [
    r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16\EXCEL.EXE",
    r"C:\Program Files\Microsoft Office\Office16\EXCEL.EXE",
    r"C:\Program Files (x86)\Microsoft Office\Office16\EXCEL.EXE",
]

ACTIONS_ENTREE_SENSIBLES = {"taper_texte", "raccourci_windows", "cliquer_ecran"}

JOURNAL_ACTIONS: List[Dict[str, Any]] = []
controle_saisie = ControleSaisieWindows() if ControleSaisieWindows is not None else None


class ActionWindowsRequest(BaseModel):
    action: Literal[
        "ouvrir_application",
        "creer_dossier",
        "generer_rapport",
        "trier_dossier",
        "taper_texte",
        "raccourci_windows",
        "cliquer_ecran",
    ]
    nom_app: str | None = None
    url_ou_arg: str | None = None
    nom_dossier: str | None = None
    format_rapport: Literal["txt", "csv"] | None = "txt"
    titre: str | None = "Rapport ANTHA"
    contenu: str | None = ""
    lignes_csv: list[list[Any]] | None = Field(default=None)
    dossier_cible: str | None = ""
    texte: str | None = None
    nom_raccourci: str | None = None
    x: int | None = None
    y: int | None = None
    bouton: Literal["left", "right", "middle"] = "left"
    confirme: bool = False


def _journaliser(action: str, resultat: Dict[str, Any]) -> None:
    JOURNAL_ACTIONS.append(
        {
            "horodatage": datetime.now().isoformat(timespec="seconds"),
            "action": action,
            "resultat": resultat,
        }
    )
    if len(JOURNAL_ACTIONS) > 100:
        del JOURNAL_ACTIONS[:-100]


def _nettoyer_nom(nom: str | None, defaut: str = "element") -> str:
    brut = (nom or "").strip()
    propre = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", brut)
    propre = re.sub(r"\s+", "_", propre).strip("._")
    return propre[:80] if propre else defaut


def _resoudre_dans_espace(sous_chemin: str | None) -> Path:
    rel = (sous_chemin or "").strip().lstrip("/\\")
    cible = (ESPACE_TRAVAIL / rel).resolve() if rel else ESPACE_TRAVAIL
    if cible != ESPACE_TRAVAIL and ESPACE_TRAVAIL not in cible.parents:
        raise ValueError("Chemin hors de l'espace de travail ANTHA autorisé.")
    return cible


def _ouvrir_application_windows(nom_app: str | None, url_ou_arg: str | None = None) -> Dict[str, Any]:
    cle = (nom_app or "").strip().lower()
    if not cle:
        return {
            "statut": "erreur",
            "detail": "Aucune application précisée.",
        }

    if cle in ("word", "winword", "winword.exe"):
        exe = shutil.which("winword") or shutil.which("WINWORD.EXE") or next(
            (p for p in CHEMINS_WORD if os.path.exists(p)), None
        )
        args = [exe] if exe else []
        if url_ou_arg:
            args.append(url_ou_arg)
        if args:
            subprocess.Popen(args, shell=False)
            return {
                "statut": "ok",
                "application": "Microsoft Word",
                "detail": f"Microsoft Word lancé ({exe}).",
            }
        try:
            os.startfile(url_ou_arg or "winword")
            return {
                "statut": "ok_repli",
                "application": "Microsoft Word",
                "detail": "Commande d'ouverture Microsoft Word envoyée.",
            }
        except Exception as exc:
            return {
                "statut": "erreur",
                "application": "Microsoft Word",
                "detail": f"Impossible de lancer Word (vérifie qu'Office est installé) : {exc}",
            }

    if cle in ("excel", "excel.exe"):
        exe = shutil.which("excel") or shutil.which("EXCEL.EXE") or next(
            (p for p in CHEMINS_EXCEL if os.path.exists(p)), None
        )
        args = [exe] if exe else []
        if url_ou_arg:
            args.append(url_ou_arg)
        if args:
            subprocess.Popen(args, shell=False)
            return {
                "statut": "ok",
                "application": "Microsoft Excel",
                "detail": f"Microsoft Excel lancé ({exe}).",
            }
        try:
            os.startfile(url_ou_arg or "excel")
            return {
                "statut": "ok_repli",
                "application": "Microsoft Excel",
                "detail": "Commande d'ouverture Microsoft Excel envoyée.",
            }
        except Exception as exc:
            return {
                "statut": "erreur",
                "application": "Microsoft Excel",
                "detail": f"Impossible de lancer Excel : {exc}",
            }

    commandes_simples: Dict[str, tuple[str, list[str]]] = {
        "bloc-notes": ("Bloc-notes", ["notepad.exe"]),
        "notepad": ("Bloc-notes", ["notepad.exe"]),
        "calculatrice": ("Calculatrice", ["calc.exe"]),
        "explorateur": ("Explorateur de fichiers", ["explorer.exe", str(ESPACE_TRAVAIL)]),
        "edge": ("Microsoft Edge", ["msedge.exe"]),
        "chrome": ("Google Chrome", ["chrome.exe"]),
        "navigateur": ("Navigateur", ["msedge.exe"]),
    }

    if cle in commandes_simples:
        libelle, cmd = commandes_simples[cle]
        if cle == "navigateur" and not shutil.which("msedge.exe"):
            chrome_path = shutil.which("chrome.exe")
            if chrome_path:
                cmd = [chrome_path]
        if url_ou_arg and cle != "explorateur":
            cmd = [*cmd, url_ou_arg]
        try:
            subprocess.Popen(cmd, shell=False)
            return {
                "statut": "ok",
                "application": libelle,
                "detail": f"{libelle} lancé.",
            }
        except Exception as exc:
            return {
                "statut": "erreur",
                "application": libelle,
                "detail": f"Impossible de lancer {libelle} : {exc}",
            }

    try:
        os.startfile(url_ou_arg or cle)
        return {
            "statut": "ok_repli",
            "application": cle,
            "detail": f"Commande d'ouverture envoyée pour « {cle} ».",
        }
    except Exception as exc:
        return {
            "statut": "erreur",
            "application": cle,
            "detail": f"Application « {cle} » introuvable ou non lancée : {exc}",
        }


def _creer_dossier_espace(nom_dossier: str | None) -> Dict[str, Any]:
    nom_propre = _nettoyer_nom(nom_dossier, "")
    if not nom_propre:
        return {
            "statut": "erreur",
            "detail": "Nom de dossier invalide ou vide.",
        }
    cible = _resoudre_dans_espace(nom_propre)
    cible.mkdir(parents=True, exist_ok=True)
    return {
        "statut": "ok",
        "dossier": str(cible.relative_to(ESPACE_TRAVAIL)),
        "detail": f"Dossier « {cible.relative_to(ESPACE_TRAVAIL)} » créé dans l'espace ANTHA.",
    }


def _generer_rapport_fichier(req: ActionWindowsRequest) -> Dict[str, Any]:
    fmt = (req.format_rapport or "txt").lower()
    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_nom = _nettoyer_nom(req.titre, "rapport_antha")
    rapports_dir = _resoudre_dans_espace("rapports")
    rapports_dir.mkdir(parents=True, exist_ok=True)

    if fmt == "csv":
        fichier_path = rapports_dir / f"{base_nom}_{horodatage}.csv"
        lignes = req.lignes_csv if req.lignes_csv else [
            ["Date", "Source", "Resume"],
            [datetime.now().isoformat(timespec="seconds"), "ANTHA", (req.contenu or "").strip()],
        ]
        with fichier_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            for ligne in lignes:
                writer.writerow(ligne if isinstance(ligne, (list, tuple)) else [ligne])
        return {
            "statut": "ok",
            "fichier": str(fichier_path.relative_to(ESPACE_TRAVAIL)),
            "detail": f"Rapport CSV généré : {fichier_path.name} ({len(lignes)} ligne(s)).",
        }

    fichier_path = rapports_dir / f"{base_nom}_{horodatage}.txt"
    en_tete = [
        f"TITRE : {(req.titre or 'Rapport ANTHA').strip()}",
        f"DATE  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "AGENT : ANTHA",
        "-" * 48,
        (req.contenu or "").strip(),
    ]
    fichier_path.write_text("\n".join(en_tete).strip() + "\n", encoding="utf-8")
    return {
        "statut": "ok",
        "fichier": str(fichier_path.relative_to(ESPACE_TRAVAIL)),
        "detail": f"Rapport texte généré : {fichier_path.name}.",
    }


def _trier_dossier_espace(dossier_cible: str | None) -> Dict[str, Any]:
    cible = _resoudre_dans_espace(dossier_cible)
    if not cible.exists() or not cible.is_dir():
        return {
            "statut": "erreur",
            "detail": f"Le dossier cible « {dossier_cible or '.'} » n'existe pas dans l'espace ANTHA.",
        }

    noms_categories = set(EXTENSIONS_CATEGORIES.keys()) | {"Autres"}
    deplaces = 0
    details_par_categorie: Dict[str, int] = {}

    for element in list(cible.iterdir()):
        if not element.is_file():
            continue
        if element.name in noms_categories:
            continue

        ext = element.suffix.lower()
        categorie_choisie = "Autres"
        for categorie, extensions in EXTENSIONS_CATEGORIES.items():
            if ext in extensions:
                categorie_choisie = categorie
                break

        dest_dir = cible / categorie_choisie
        dest_dir.mkdir(parents=True, exist_ok=True)
        destination = dest_dir / element.name

        if destination.exists():
            stem = element.stem
            suffix = element.suffix
            compteur = 1
            while (dest_dir / f"{stem}_{compteur}{suffix}").exists():
                compteur += 1
            destination = dest_dir / f"{stem}_{compteur}{suffix}"

        element.replace(destination)
        deplaces += 1
        details_par_categorie[categorie_choisie] = details_par_categorie.get(categorie_choisie, 0) + 1

    resume_cats = ", ".join(f"{k}: {v}" for k, v in details_par_categorie.items()) or "aucun fichier déplacé"
    return {
        "statut": "ok",
        "deplaces": deplaces,
        "categories": details_par_categorie,
        "detail": f"Tri terminé dans « {cible.relative_to(ESPACE_TRAVAIL) if cible != ESPACE_TRAVAIL else '.'} » ({deplaces} fichier(s) — {resume_cats}).",
    }


def _executer_saisie_windows(req: ActionWindowsRequest) -> Dict[str, Any]:
    if controle_saisie is None:
        return {
            "statut": "erreur",
            "detail": "Module ControleSaisieWindows ou pyautogui indisponible dans l'environnement actif.",
        }

    if req.action == "taper_texte":
        return controle_saisie.taper_texte(req.texte or "")

    if req.action == "raccourci_windows":
        return controle_saisie.executer_raccourci(req.nom_raccourci or "")

    if req.action == "cliquer_ecran":
        if req.x is None or req.y is None:
            return {
                "statut": "erreur",
                "detail": "Les coordonnées x et y sont requises pour cliquer_ecran.",
            }
        return controle_saisie.cliquer_position(req.x, req.y, bouton=req.bouton)

    return {
        "statut": "erreur",
        "detail": f"Action de saisie inconnue : {req.action}",
    }


@router.post("/action")
async def executer_action_windows(req: ActionWindowsRequest) -> Dict[str, Any]:
    try:
        if req.action in ACTIONS_ENTREE_SENSIBLES and not req.confirme:
            resultat = {
                "statut": "confirmation_requise",
                "detail": (
                    f"L'action « {req.action} » agit directement sur le clavier ou la souris. "
                    "Passe confirme=true pour l'exécuter."
                ),
            }
            _journaliser(req.action, resultat)
            return {
                "ok": False,
                "confirmation_requise": True,
                "erreur": resultat["detail"],
                "resultat": resultat,
            }

        if req.action == "ouvrir_application":
            resultat = _ouvrir_application_windows(req.nom_app, req.url_ou_arg)
        elif req.action == "creer_dossier":
            resultat = _creer_dossier_espace(req.nom_dossier)
        elif req.action == "generer_rapport":
            resultat = _generer_rapport_fichier(req)
        elif req.action == "trier_dossier":
            resultat = _trier_dossier_espace(req.dossier_cible)
        elif req.action in ACTIONS_ENTREE_SENSIBLES:
            resultat = _executer_saisie_windows(req)
        else:
            resultat = {"statut": "erreur", "detail": "Action inconnue."}

        ok = resultat.get("statut") in ("ok", "ok_repli")
        _journaliser(req.action, resultat)
        return {
            "ok": ok,
            "resultat": resultat,
            **({} if ok else {"erreur": resultat.get("detail")}),
        }
    except ValueError as exc:
        resultat = {"statut": "refuse", "detail": str(exc)}
        _journaliser(req.action, resultat)
        return {
            "ok": False,
            "erreur": str(exc),
            "resultat": resultat,
        }


@router.get("/journal")
async def lire_journal_windows() -> Dict[str, Any]:
    return {
        "espace_travail": str(ESPACE_TRAVAIL),
        "journal": JOURNAL_ACTIONS[-30:],
    }