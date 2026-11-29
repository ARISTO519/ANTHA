import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from automatisation.executeur_fichiers import ExecuteurFichiers
from automatisation.windows_controleur import WindowsControleur
from cerveau_ia.langues import (
    LANGUES_AUTORISEES,
    SYSTEM_PROMPT_MULTILINGUE,
    construire_instruction_langue,
)
from cerveau_ia.memoire import GestionnaireMemoire
from cerveau_ia.planificateur import PlanificateurTaches
from cerveau_ia.raisonnement import MoteurRaisonnement
from cerveau_ia.securite import ControleurSecurite
from cerveau_ia.verificateur import VerificateurResultat

router = APIRouter(prefix="/api", tags=["ANTHA"])

memoire = GestionnaireMemoire()
securite = ControleurSecurite(memoire)
raisonnement = MoteurRaisonnement()
planificateur = PlanificateurTaches(raisonnement)
verificateur = VerificateurResultat()
executeur_fichiers = ExecuteurFichiers()
windows_ctrl = WindowsControleur()

DIRECTIVE_REFLEXION_ANTHA = """
[Directive interne silencieuse]
Réfléchis en silence avant d'écrire :
1. Identifie le besoin réel de l'utilisateur, le contexte et les éventuels risques ou ambiguïtés.
2. Privilégie l'écoute et l'échange naturel : si l'utilisateur veut simplement discuter ou saluer, réponds chaleureusement sans transformer la discussion en cours ou en leçon.
3. N'affiche JAMAIS ces étapes, titres d'analyse ou explications méta dans ta réponse.
4. Réponds directement de manière claire, utile et 100 % rédigée dans la langue demandée.
""".strip()


class RequeteMessage(BaseModel):
    utilisateur_id: int = Field(..., ge=1)
    message: str = Field(..., min_length=1)
    mode: Optional[str] = Field(default=None, description="connecte ou hors_ligne")
    langue: Optional[str] = Field(default="auto", description="auto, fr, ln, kg, sw, lua, en")
    historique: Optional[List[Dict[str, Any]]] = None
    stream: bool = Field(default=False)


class RequetePlanification(BaseModel):
    utilisateur_id: int = Field(..., ge=1)
    objectif: str = Field(..., min_length=1)
    mode: Optional[str] = Field(default=None, description="connecte ou hors_ligne")


class RequeteDecisionTache(BaseModel):
    tache_id: int = Field(..., ge=1)
    utilisateur_id: int = Field(..., ge=1)
    approuver: bool


class RequetePreferencesUtilisateur(BaseModel):
    mode_prefere: Optional[str] = Field(default=None, pattern="^(connecte|hors_ligne)$")
    automatisation_active: Optional[bool] = None


class ActionWindowsRequest(BaseModel):
    action: str = Field(..., min_length=1)
    nom_app: Optional[str] = None
    url_ou_arg: Optional[str] = None
    nom_dossier: Optional[str] = None
    source: Optional[str] = None
    destination: Optional[str] = None
    nom_fichier: Optional[str] = None
    contenu_texte: Optional[str] = None
    lignes: Optional[List[List[Any]]] = None
    texte: Optional[str] = None
    ouvrir_apres: bool = False
    confirme: bool = False


def _normaliser_code_langue(langue: Optional[str]) -> str:
    code = (langue or "auto").strip().lower()
    if code in LANGUES_AUTORISEES:
        return code
    return "auto"


def _verifier_utilisateur_actif(utilisateur_id: int) -> dict:
    utilisateur = memoire.obtenir_utilisateur(utilisateur_id)
    if not utilisateur:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable.")
    if int(utilisateur.get("est_bloque") or 0) == 1:
        raise HTTPException(
            status_code=423,
            detail={
                "code": "COMPTE_BLOQUE",
                "erreur": utilisateur.get("raison_blocage") or "Ce compte est bloqué par l'administrateur.",
            },
        )
    return utilisateur


def _extraire_prenom(utilisateur: dict) -> str:
    nom_complet = str(utilisateur.get("nom_complet") or utilisateur.get("nom") or "").strip()
    if nom_complet:
        return nom_complet.split()[0]
    email = str(utilisateur.get("email") or "").strip()
    if "@" in email:
        prefixe = email.split("@")[0].replace(".", " ").replace("_", " ").replace("-", " ").strip()
        if prefixe:
            return prefixe.split()[0].capitalize()
    return "ami"


def _parser_plan_json(plan_val: object) -> List[dict]:
    if isinstance(plan_val, list):
        return [item for item in plan_val if isinstance(item, dict)]
    if isinstance(plan_val, str) and plan_val.strip():
        try:
            donnee = json.loads(plan_val)
            if isinstance(donnee, list):
                return [item for item in donnee if isinstance(item, dict)]
        except Exception:
            return []
    return []


def _fusionner_historique(
    historique_db: List[dict],
    historique_req: Optional[List[Dict[str, Any]]],
    limite: int = 6,
) -> List[dict]:
    combine: List[dict] = []
    vus = set()

    for item in historique_db or []:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role") or "").strip()
        contenu = str(item.get("contenu") or "").strip()
        if not contenu:
            continue
        cle = (role, contenu)
        if cle not in vus:
            vus.add(cle)
            combine.append({"role": role or "utilisateur", "contenu": contenu})

    for item in historique_req or []:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role") or "").strip()
        contenu = str(item.get("contenu") or "").strip()
        if not contenu:
            continue
        cle = (role, contenu)
        if cle not in vus:
            vus.add(cle)
            combine.append({"role": role or "utilisateur", "contenu": contenu})

    return combine[-limite:]


def _construire_message_reflechi(
    message: str,
    historique: List[dict],
    mode: str,
    automatisation_active: bool,
    code_langue: str = "auto",
    prenom_utilisateur: str = "ami",
) -> str:
    nb_echanges = len(historique) if isinstance(historique, list) else 0
    instruction_langue = construire_instruction_langue(code_langue).strip()
    blocs = [
        SYSTEM_PROMPT_MULTILINGUE.strip(),
        instruction_langue,
        DIRECTIVE_REFLEXION_ANTHA,
        f"[Contexte session: interlocuteur={prenom_utilisateur}, mode={mode}, langue={code_langue}, "
        f"automatisation_active={automatisation_active}, messages_contexte={nb_echanges}]",
        f"[Message utilisateur]\n{message.strip()}",
    ]
    return "\n\n".join(b for b in blocs if b)


def _generer_flux_et_sauvegarder(
    utilisateur_id: int,
    message_enrichi: str,
    historique: List[dict],
    mode_cible: str,
):
    chunks_texte: List[str] = []
    try:
        for ligne_json in raisonnement.stream_reponse(
            message=message_enrichi,
            historique=historique,
            mode=mode_cible,
        ):
            try:
                donnee = json.loads(ligne_json)
                if isinstance(donnee, dict) and isinstance(donnee.get("token"), str):
                    chunks_texte.append(donnee["token"])
            except Exception:
                pass
            yield ligne_json
    finally:
        texte_complet = "".join(chunks_texte).strip()
        if texte_complet:
            try:
                memoire.ajouter_message_memoire(
                    utilisateur_id=utilisateur_id,
                    role="antha",
                    contenu=texte_complet,
                )
            except Exception:
                pass


@router.get("/sante")
def verifier_sante() -> dict:
    db_ok = memoire.tester_connexion()
    return {
        "statut": "en_ligne" if db_ok else "degrade",
        "base_donnees_ok": db_ok,
        "mode_par_defaut": raisonnement.mode_defaut,
        "espace_travail": str(executeur_fichiers.bac_a_sable),
    }


@router.get("/espace")
def lire_espace_travail() -> dict:
    resultat = executeur_fichiers.lister_espace()
    if not resultat.succes:
        raise HTTPException(status_code=500, detail=resultat.details)
    return {
        "espace_travail": str(executeur_fichiers.bac_a_sable),
        "details": resultat.details,
        "elements": resultat.elements_touches,
    }


@router.get("/utilisateur/{utilisateur_id}")
def lire_utilisateur(utilisateur_id: int) -> dict:
    utilisateur = _verifier_utilisateur_actif(utilisateur_id)
    return {"utilisateur": utilisateur}


@router.patch("/utilisateur/{utilisateur_id}/preferences")
def mettre_a_jour_preferences(
    utilisateur_id: int,
    requete: RequetePreferencesUtilisateur,
) -> dict:
    _verifier_utilisateur_actif(utilisateur_id)

    if not memoire.tester_connexion():
        raise HTTPException(status_code=503, detail="Base de données indisponible.")

    champs = []
    valeurs = []

    if requete.mode_prefere is not None:
        champs.append("mode_prefere = %s")
        valeurs.append(requete.mode_prefere)

    if requete.automatisation_active is not None:
        champs.append("automatisation_active = %s")
        valeurs.append(1 if requete.automatisation_active else 0)

    if champs:
        valeurs.append(utilisateur_id)
        with memoire._connecter() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"UPDATE utilisateurs SET {', '.join(champs)} WHERE id = %s",
                    tuple(valeurs),
                )
                conn.commit()

    utilisateur_maj = memoire.obtenir_utilisateur(utilisateur_id)
    return {"utilisateur": utilisateur_maj}


@router.get("/memoire/{utilisateur_id}")
def lire_memoire_utilisateur(utilisateur_id: int, limite: int = 20) -> dict:
    _verifier_utilisateur_actif(utilisateur_id)

    historique = memoire.lire_historique_recent(utilisateur_id, limite=limite)
    return {
        "utilisateur_id": utilisateur_id,
        "messages": historique,
    }


@router.delete("/memoire/{utilisateur_id}")
def effacer_memoire_utilisateur(utilisateur_id: int) -> dict:
    _verifier_utilisateur_actif(utilisateur_id)

    if not memoire.tester_connexion():
        raise HTTPException(status_code=503, detail="Base de données indisponible.")

    supprimes = memoire.effacer_memoire_utilisateur(utilisateur_id)
    return {
        "utilisateur_id": utilisateur_id,
        "messages_supprimes": supprimes,
    }


@router.post("/discuter")
def discuter_avec_antha(requete: RequeteMessage):
    utilisateur = _verifier_utilisateur_actif(requete.utilisateur_id)
    prenom = _extraire_prenom(utilisateur)

    automatisation_active = bool(utilisateur.get("automatisation_active", 0))
    mode_cible = requete.mode or utilisateur.get("mode_prefere") or raisonnement.mode_defaut
    code_langue = _normaliser_code_langue(requete.langue)

    decision = securite.analyser_demande(
        utilisateur_id=requete.utilisateur_id,
        texte=requete.message,
        automatisation_active=automatisation_active,
    )

    memoire.ajouter_message_memoire(
        utilisateur_id=requete.utilisateur_id,
        role="utilisateur",
        contenu=requete.message,
    )

    if not decision.autorise:
        reponse_texte = f"Action bloquée : {decision.raison}"
        mode_utilise = "securite_blocage"
    elif decision.confirmation_requise:
        reponse_texte = (
            f"Confirmation requise ({decision.niveau_risque}) : {decision.raison} "
            "Confirme explicitement si tu souhaites que j'exécute cette action."
        )
        mode_utilise = "securite_confirmation"
    else:
        historique_db = memoire.lire_historique_recent(requete.utilisateur_id, limite=6)
        historique = _fusionner_historique(historique_db, requete.historique, limite=6)
        message_enrichi = _construire_message_reflechi(
            message=requete.message,
            historique=historique,
            mode=mode_cible,
            automatisation_active=automatisation_active,
            code_langue=code_langue,
            prenom_utilisateur=prenom,
        )

        if requete.stream:
            return StreamingResponse(
                _generer_flux_et_sauvegarder(
                    utilisateur_id=requete.utilisateur_id,
                    message_enrichi=message_enrichi,
                    historique=historique,
                    mode_cible=mode_cible,
                ),
                media_type="application/x-ndjson",
            )

        resultat_ia = raisonnement.generer_reponse(
            message=message_enrichi,
            historique=historique,
            mode=mode_cible,
        )
        reponse_texte = resultat_ia["reponse"]
        mode_utilise = resultat_ia["mode_utilise"]

    memoire.ajouter_message_memoire(
        utilisateur_id=requete.utilisateur_id,
        role="antha",
        contenu=reponse_texte,
    )

    return {
        "utilisateur_id": requete.utilisateur_id,
        "mode_utilise": mode_utilise,
        "langue_utilisee": code_langue,
        "securite": {
            "autorise": decision.autorise,
            "confirmation_requise": decision.confirmation_requise,
            "niveau_risque": decision.niveau_risque,
            "raison": decision.raison,
        },
        "reponse": reponse_texte,
    }


@router.post("/planifier")
def planifier_objectif(requete: RequetePlanification) -> dict:
    utilisateur = _verifier_utilisateur_actif(requete.utilisateur_id)

    automatisation_active = bool(utilisateur.get("automatisation_active", 0))
    mode_cible = requete.mode or utilisateur.get("mode_prefere") or raisonnement.mode_defaut

    decision = securite.analyser_demande(
        utilisateur_id=requete.utilisateur_id,
        texte=requete.objectif,
        automatisation_active=automatisation_active,
    )

    if not decision.autorise:
        tache_id = memoire.creer_tache(
            utilisateur_id=requete.utilisateur_id,
            objectif=requete.objectif,
            plan=[],
            statut="annulee",
        )
        raise HTTPException(
            status_code=403,
            detail={"tache_id": tache_id, "raison": decision.raison},
        )

    plan = planificateur.generer_plan(objectif=requete.objectif, mode=mode_cible)
    rapport = verificateur.verifier_plan(plan)

    statut_initial = "attente_confirmation" if decision.confirmation_requise else "en_attente"
    tache_id = memoire.creer_tache(
        utilisateur_id=requete.utilisateur_id,
        objectif=requete.objectif,
        plan=plan,
        statut=statut_initial,
    )

    return {
        "tache_id": tache_id,
        "statut": statut_initial,
        "confirmation_requise": decision.confirmation_requise,
        "niveau_risque": decision.niveau_risque,
        "plan": plan,
        "verification": {
            "valide": rapport.valide,
            "score_confiance": rapport.score_confiance,
            "observations": rapport.observations,
        },
    }


@router.get("/taches/{utilisateur_id}")
def lister_taches(utilisateur_id: int, limite: int = 20) -> dict:
    _verifier_utilisateur_actif(utilisateur_id)

    if not memoire.tester_connexion():
        raise HTTPException(status_code=503, detail="Base de données indisponible.")

    with memoire._connecter() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, utilisateur_id, objectif, plan_json, statut, resultat, cree_le
                FROM taches
                WHERE utilisateur_id = %s
                ORDER BY id DESC
                LIMIT %s
                """,
                (utilisateur_id, limite),
            )
            lignes = cur.fetchall()

    taches: List[dict] = []
    for ligne in lignes:
        taches.append(
            {
                "id": ligne["id"],
                "objectif": ligne["objectif"],
                "plan": _parser_plan_json(ligne.get("plan_json")),
                "statut": ligne["statut"],
                "resultat": ligne.get("resultat"),
                "cree_le": str(ligne["cree_le"]) if ligne.get("cree_le") else None,
            }
        )

    return {"utilisateur_id": utilisateur_id, "taches": taches}


@router.post("/taches/decision")
def decider_tache(requete: RequeteDecisionTache) -> dict:
    _verifier_utilisateur_actif(requete.utilisateur_id)

    if not memoire.tester_connexion():
        raise HTTPException(status_code=503, detail="Base de données indisponible.")

    with memoire._connecter() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, utilisateur_id, objectif, plan_json, statut FROM taches WHERE id = %s AND utilisateur_id = %s",
                (requete.tache_id, requete.utilisateur_id),
            )
            tache = cur.fetchone()
            if not tache:
                raise HTTPException(status_code=404, detail="Tâche introuvable.")

            if not requete.approuver:
                cur.execute(
                    "UPDATE taches SET statut = %s, resultat = %s WHERE id = %s",
                    ("annulee", "Annulée explicitement par l'utilisateur.", requete.tache_id),
                )
                conn.commit()
                return {"tache_id": requete.tache_id, "statut": "annulee"}

            cur.execute(
                "UPDATE taches SET statut = %s WHERE id = %s",
                ("en_cours", requete.tache_id),
            )
            conn.commit()

            plan_liste = _parser_plan_json(tache.get("plan_json"))
            objectif = tache["objectif"]
            journal_etapes: List[str] = []
            fichiers_crees: List[str] = []
            tout_ok = True

            for etape in plan_liste:
                res_exec = executeur_fichiers.executer_etape_plan(
                    etape=etape,
                    objectif_global=objectif,
                )
                journal_etapes.append(res_exec.details)
                fichiers_crees.extend(res_exec.elements_touches)
                if not res_exec.succes:
                    tout_ok = False

            synthese = (
                f"Exécution terminée pour « {objectif} » ({len(plan_liste)} étape(s)). "
                + (" | ".join(journal_etapes) if journal_etapes else "Aucune étape.")
            )
            rapport = verificateur.verifier_resultat(synthese)
            statut_final = "terminee" if (tout_ok and rapport.valide) else "echec"

            cur.execute(
                "UPDATE taches SET statut = %s, resultat = %s WHERE id = %s",
                (statut_final, synthese, requete.tache_id),
            )
            conn.commit()

    return {
        "tache_id": requete.tache_id,
        "statut": statut_final,
        "resultat": synthese,
        "elements_touches": fichiers_crees,
        "verification": {
            "valide": rapport.valide,
            "score_confiance": rapport.score_confiance,
            "observations": rapport.observations,
        },
    }


@router.post("/windows/action")
def executer_action_windows(req: ActionWindowsRequest) -> Dict[str, Any]:
    action = (req.action or "").strip().lower()

    if windows_ctrl.est_action_sensible(action) and not req.confirme:
        return {
            "ok": False,
            "confirmation_requise": True,
            "action": action,
            "raison": (
                f"L'action '{action}' est sensible. "
                "Confirme explicitement pour l'exécuter."
            ),
        }

    if action == "ouvrir_application":
        res = windows_ctrl.ouvrir_application(req.nom_app or "", req.url_ou_arg)
    elif action == "creer_dossier":
        res = windows_ctrl.creer_dossier(req.nom_dossier or "")
    elif action == "copier_fichier":
        res = windows_ctrl.copier_fichier(req.source or "", req.destination or "")
    elif action == "deplacer_fichier":
        res = windows_ctrl.deplacer_fichier(req.source or "", req.destination or "")
    elif action == "creer_document_word":
        res = windows_ctrl.creer_document_word(
            req.nom_fichier or "document_antha.docx",
            req.contenu_texte or "",
            ouvrir_apres=req.ouvrir_apres,
        )
    elif action == "creer_classeur_excel":
        res = windows_ctrl.creer_classeur_excel(
            req.nom_fichier or "classeur_antha.xlsx",
            req.lignes or [],
            ouvrir_apres=req.ouvrir_apres,
        )
    elif action == "taper_texte_clavier":
        res = windows_ctrl.taper_texte_clavier(req.texte or "")
    else:
        return {
            "ok": False,
            "erreur": f"Action Windows inconnue : '{action}'",
        }

    return {
        "ok": res.get("statut") in ("ok", "ok_repli"),
        "resultat": res,
        "journal_count": len(windows_ctrl.journal),
    }


@router.get("/windows/journal")
def lire_journal_windows() -> Dict[str, Any]:
    return {
        "workspace": str(windows_ctrl.workspace),
        "journal": windows_ctrl.journal[-30:],
    }