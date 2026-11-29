import hashlib
import hmac
import os
import secrets
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage
from typing import Any, Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, EmailStr, Field

router = APIRouter(prefix="/api", tags=["Authentification & Admin"])

ADMIN_EMAILS_DEFAUT = ["aristotesindulukoki02@gmail.com"]
HASH_SEL = os.getenv("ANTHA_AUTH_SALT", "antha_secret_salt_2026")


class InscriptionRequest(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=6, max_length=128)
    nom_complet: Optional[str] = Field(default=None, max_length=120)


class ConnexionRequest(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=1, max_length=128)


class ConnexionDirecteRequest(BaseModel):
    email: EmailStr


class MotDePasseOublieRequest(BaseModel):
    email: EmailStr


class ReinitialiserMotDePasseRequest(BaseModel):
    email: EmailStr
    code: str = Field(min_length=4, max_length=12)
    nouveau_mot_de_passe: str = Field(min_length=6, max_length=128)


class BlocageAdminRequest(BaseModel):
    admin_id: int = Field(gt=0)
    cible_id: int = Field(gt=0)
    bloquer: bool
    raison: Optional[str] = Field(default=None, max_length=255)


class RoleAdminRequest(BaseModel):
    admin_id: int = Field(gt=0)
    cible_id: int = Field(gt=0)
    role: str = Field(pattern="^(utilisateur|admin)$")


class SignalementCreateRequest(BaseModel):
    utilisateur_id: int = Field(gt=0)
    email: Optional[str] = Field(default=None, max_length=190)
    categorie: str = Field(min_length=2, max_length=100)
    gravite: str = Field(default="critique", max_length=30)
    message: str = Field(min_length=1, max_length=2000)


class SignalementStatutRequest(BaseModel):
    admin_id: int = Field(gt=0)
    signalement_id: int = Field(gt=0)
    statut: str = Field(pattern="^(nouveau|en_cours|traite)$")


def _emails_admin_configures() -> set[str]:
    extra = os.getenv("ANTHA_ADMIN_EMAILS", "")
    liste = set(ADMIN_EMAILS_DEFAUT)
    for item in extra.split(","):
        propre = item.strip().lower()
        if propre:
            liste.add(propre)
    return liste


def _est_email_admin(email: Optional[str]) -> bool:
    if not email:
        return False
    return email.strip().lower() in _emails_admin_configures()


def _hasher_secret(secret: str) -> str:
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        secret.encode("utf-8"),
        HASH_SEL.encode("utf-8"),
        120_000,
    )
    return f"pbkdf2_sha256${dk.hex()}"


def _verifier_secret(secret: str, stocke: Optional[str]) -> bool:
    if not secret or not stocke:
        return False
    if stocke.startswith("pbkdf2_sha256$"):
        attendu = stocke.split("$", 1)[1]
        calcul = hashlib.pbkdf2_hmac(
            "sha256",
            secret.encode("utf-8"),
            HASH_SEL.encode("utf-8"),
            120_000,
        ).hex()
        return hmac.compare_digest(calcul, attendu)
    sha_hex = hashlib.sha256(secret.encode("utf-8")).hexdigest()
    return hmac.compare_digest(secret, stocke) or hmac.compare_digest(sha_hex, stocke)


def _hasher_code_otp(code: str) -> str:
    return hashlib.sha256(f"{HASH_SEL}:{code.strip()}".encode("utf-8")).hexdigest()


def _ouvrir_connexion_mysql():
    try:
        from api_fastapi import routes as antha_routes  # type: ignore

        for fn_name in ("obtenir_connexion", "get_db_connection", "connecter_db", "connexion_db"):
            fn = getattr(antha_routes, fn_name, None)
            if callable(fn):
                return fn()
    except Exception:
        pass

    try:
        import base_donnees as bd  # type: ignore

        for fn_name in ("obtenir_connexion", "get_db_connection", "connecter_db", "connexion_db"):
            fn = getattr(bd, fn_name, None)
            if callable(fn):
                return fn()
    except Exception:
        pass

    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "antha_db")

    try:
        import pymysql
        from pymysql.cursors import DictCursor

        return pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=False,
        )
    except ImportError:
        import mysql.connector

        return mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
        )


def _curseur_dict(conn: Any):
    try:
        return conn.cursor(dictionary=True)
    except TypeError:
        return conn.cursor()


def _resoudre_offre_id_defaut(cur: Any) -> int:
    env_offre = os.getenv("ANTHA_DEFAULT_OFFRE_ID", "").strip()
    if env_offre.isdigit() and int(env_offre) > 0:
        return int(env_offre)

    for table_offre in ("offres", "plans", "abonnements"):
        try:
            cur.execute(f"SELECT id FROM {table_offre} ORDER BY id ASC LIMIT 1")
            row = cur.fetchone()
            if row and row.get("id") is not None:
                return int(row["id"])
        except Exception:
            continue

    return 1


def _colonnes_utilisateurs(cur: Any) -> dict[str, dict]:
    cur.execute("DESCRIBE utilisateurs")
    rows = cur.fetchall() or []
    cols: dict[str, dict] = {}
    for r in rows:
        field = r.get("Field") if isinstance(r, dict) else r[0]
        if field:
            cols[str(field)] = r if isinstance(r, dict) else {"Field": field}
    return cols


def _inserer_utilisateur(
    cur: Any,
    *,
    nom: str,
    email: str,
    mot_de_passe_hash: str,
    fournisseur_auth: str,
    role: str,
) -> Optional[int]:
    cols = _colonnes_utilisateurs(cur)
    offre_id_val = _resoudre_offre_id_defaut(cur)

    candidats: list[tuple[str, Any]] = []
    if "nom" in cols:
        candidats.append(("nom", nom))
    if "nom_complet" in cols:
        candidats.append(("nom_complet", nom))
    if "email" in cols:
        candidats.append(("email", email))
    if "mot_de_passe_hash" in cols:
        candidats.append(("mot_de_passe_hash", mot_de_passe_hash))
    if "fournisseur_auth" in cols:
        candidats.append(("fournisseur_auth", fournisseur_auth))
    if "role" in cols:
        candidats.append(("role", role))
    if "est_bloque" in cols:
        candidats.append(("est_bloque", 0))
    if "offre_id" in cols:
        candidats.append(("offre_id", offre_id_val))

    if not candidats:
        raise RuntimeError("Aucune colonne insérable détectée dans la table utilisateurs.")

    colonnes_sql = ", ".join(col for col, _ in candidats)
    placeholders_sql = ", ".join(["%s"] * len(candidats))
    valeurs = tuple(val for _, val in candidats)

    cur.execute(
        f"INSERT INTO utilisateurs ({colonnes_sql}) VALUES ({placeholders_sql})",
        valeurs,
    )

    user_id = getattr(cur, "lastrowid", None)
    if not user_id:
        cur.execute("SELECT id FROM utilisateurs WHERE email = %s LIMIT 1", (email,))
        row = cur.fetchone()
        if row:
            user_id = row.get("id") if isinstance(row, dict) else row[0]
    return int(user_id) if user_id is not None else None


def _envoyer_email_smtp(destinataire: str, sujet: str, corps: str) -> None:
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_from = os.getenv("SMTP_FROM", smtp_user or "no-reply@antha.local").strip()

    if not smtp_host or not smtp_user or not smtp_pass:
        print(f"[ANTHA MAIL DEV] À: {destinataire} | Sujet: {sujet} | {corps}")
        return

    msg = EmailMessage()
    msg["From"] = smtp_from
    msg["To"] = destinataire
    msg["Subject"] = sujet
    msg.set_content(corps)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)


def _verifier_admin(cur: Any, admin_id: Optional[int]) -> dict:
    if not admin_id or admin_id <= 0:
        raise HTTPException(status_code=403, detail="Accès administrateur requis.")

    cur.execute(
        "SELECT id, email, role, est_bloque FROM utilisateurs WHERE id = %s LIMIT 1",
        (admin_id,),
    )
    admin = cur.fetchone()
    if not admin or int(admin.get("est_bloque", 0)) == 1:
        raise HTTPException(status_code=403, detail="Droits administrateur invalides ou compte bloqué.")

    role_effectif = "admin" if (admin.get("role") == "admin" or _est_email_admin(admin.get("email"))) else "utilisateur"
    if role_effectif != "admin":
        raise HTTPException(status_code=403, detail="Droits administrateur requis.")

    admin["role"] = "admin"
    return admin


@router.post("/auth/inscription")
def inscrire_compte(payload: InscriptionRequest):
    email_norm = payload.email.strip().lower()
    role_initial = "admin" if _est_email_admin(email_norm) else "utilisateur"
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        cur.execute("SELECT id FROM utilisateurs WHERE email = %s LIMIT 1", (email_norm,))
        if cur.fetchone():
            raise HTTPException(status_code=409, detail="Un compte existe déjà avec cet email.")

        mdp_hash = _hasher_secret(payload.mot_de_passe)
        nom_propre = (
            payload.nom_complet.strip()
            if payload.nom_complet and payload.nom_complet.strip()
            else email_norm.split("@")[0].replace(".", " ").replace("_", " ").replace("-", " ").title()
        )
        user_id = _inserer_utilisateur(
            cur,
            nom=nom_propre,
            email=email_norm,
            mot_de_passe_hash=mdp_hash,
            fournisseur_auth="local",
            role=role_initial,
        )
        conn.commit()

        return {
            "ok": True,
            "utilisateur": {
                "id": user_id,
                "nom_complet": nom_propre,
                "email": email_norm,
                "role": role_initial,
                "est_bloque": 0,
            },
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur inscription : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/auth/connexion")
def connecter_compte(payload: ConnexionRequest):
    email_norm = payload.email.strip().lower()
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        cur.execute(
            """
            SELECT id, nom_complet, email, mot_de_passe_hash, role, est_bloque, raison_blocage
            FROM utilisateurs
            WHERE email = %s
            LIMIT 1
            """,
            (email_norm,),
        )
        user = cur.fetchone()
        if not user or not _verifier_secret(payload.mot_de_passe, user.get("mot_de_passe_hash")):
            raise HTTPException(status_code=401, detail={"erreur": "Email ou mot de passe incorrect."})

        if int(user.get("est_bloque", 0)) == 1:
            raise HTTPException(
                status_code=423,
                detail={
                    "code": "COMPTE_BLOQUE",
                    "erreur": user.get("raison_blocage") or "Ce compte est bloqué par l'administrateur.",
                },
            )

        role_effectif = "admin" if (user.get("role") == "admin" or _est_email_admin(email_norm)) else "utilisateur"
        cur.execute(
            "UPDATE utilisateurs SET role = %s, derniere_connexion = NOW() WHERE id = %s",
            (role_effectif, user["id"]),
        )
        conn.commit()

        return {
            "ok": True,
            "utilisateur": {
                "id": user["id"],
                "nom_complet": user.get("nom_complet"),
                "email": email_norm,
                "role": role_effectif,
                "est_bloque": 0,
            },
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur connexion : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/auth/connexion-directe")
def connexion_directe_mail(payload: ConnexionDirecteRequest):
    email_norm = payload.email.strip().lower()
    role_effectif = "admin" if _est_email_admin(email_norm) else "utilisateur"
    nom_par_defaut = email_norm.split("@")[0].replace(".", " ").replace("_", " ").replace("-", " ").title()

    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        cur.execute(
            """
            SELECT id, nom_complet, email, role, est_bloque, raison_blocage
            FROM utilisateurs
            WHERE email = %s
            LIMIT 1
            """,
            (email_norm,),
        )
        user = cur.fetchone()

        if user:
            if int(user.get("est_bloque", 0)) == 1:
                raise HTTPException(
                    status_code=403,
                    detail={"erreur": user.get("raison_blocage") or "Ce compte est bloqué par l'administrateur."},
                )
            role_final = "admin" if (user.get("role") == "admin" or role_effectif == "admin") else "utilisateur"
            cur.execute(
                "UPDATE utilisateurs SET role = %s, derniere_connexion = NOW() WHERE id = %s",
                (role_final, user["id"]),
            )
            conn.commit()
            return {
                "ok": True,
                "utilisateur": {
                    "id": user["id"],
                    "nom_complet": user.get("nom_complet") or nom_par_defaut,
                    "email": email_norm,
                    "role": role_final,
                    "est_bloque": 0,
                },
            }

        mdp_genere = _hasher_secret(secrets.token_urlsafe(16))
        user_id = _inserer_utilisateur(
            cur,
            nom=nom_par_defaut,
            email=email_norm,
            mot_de_passe_hash=mdp_genere,
            fournisseur_auth="mail_direct",
            role=role_effectif,
        )
        conn.commit()

        return {
            "ok": True,
            "utilisateur": {
                "id": user_id,
                "nom_complet": nom_par_defaut,
                "email": email_norm,
                "role": role_effectif,
                "est_bloque": 0,
            },
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur connexion directe : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/auth/mot-de-passe-oublie")
def mot_de_passe_oublie(payload: MotDePasseOublieRequest):
    email_norm = payload.email.strip().lower()
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        cur.execute("SELECT id, est_bloque FROM utilisateurs WHERE email = %s LIMIT 1", (email_norm,))
        user = cur.fetchone()
        if user and int(user.get("est_bloque", 0)) == 0:
            code_otp = f"{secrets.randbelow(1_000_000):06d}"
            expire_le = datetime.utcnow() + timedelta(minutes=15)
            cur.execute(
                """
                INSERT INTO codes_reinitialisation (utilisateur_id, code_hash, tentatives, utilise, expire_le)
                VALUES (%s, %s, 0, 0, %s)
                """,
                (user["id"], _hasher_code_otp(code_otp), expire_le.isoformat(sep=" ")),
            )
            conn.commit()
            _envoyer_email_smtp(
                email_norm,
                "Code de réinitialisation ANTHA",
                f"Votre code à 6 chiffres pour réinitialiser votre mot de passe est : {code_otp} (valable 15 minutes).",
            )
        return {"ok": True, "message": "Si cet email existe, un code à 6 chiffres a été envoyé."}
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur envoi code : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/auth/reinitialiser-mot-de-passe")
def reinitialiser_mot_de_passe(payload: ReinitialiserMotDePasseRequest):
    email_norm = payload.email.strip().lower()
    code_norm = payload.code.strip()
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        cur.execute(
            "SELECT id, est_bloque FROM utilisateurs WHERE email = %s LIMIT 1",
            (email_norm,),
        )
        user = cur.fetchone()
        if not user or int(user.get("est_bloque", 0)) == 1:
            raise HTTPException(status_code=400, detail="Code invalide ou expiré.")

        cur.execute(
            """
            SELECT id, code_hash, tentatives, expire_le
            FROM codes_reinitialisation
            WHERE utilisateur_id = %s AND utilise = 0
            ORDER BY id DESC
            LIMIT 1
            """,
            (user["id"],),
        )
        otp_row = cur.fetchone()
        if not otp_row:
            raise HTTPException(status_code=400, detail="Code invalide ou expiré.")

        if int(otp_row.get("tentatives", 0)) >= 5:
            cur.execute("UPDATE codes_reinitialisation SET utilise = 1 WHERE id = %s", (otp_row["id"],))
            conn.commit()
            raise HTTPException(status_code=429, detail="Trop de tentatives. Demande un nouveau code.")

        expire_le = otp_row.get("expire_le")
        if isinstance(expire_le, str):
            expire_le = datetime.fromisoformat(expire_le)
        if not expire_le or expire_le < datetime.utcnow():
            cur.execute("UPDATE codes_reinitialisation SET utilise = 1 WHERE id = %s", (otp_row["id"],))
            conn.commit()
            raise HTTPException(status_code=400, detail="Code expiré. Demande un nouveau code.")

        if otp_row.get("code_hash") != _hasher_code_otp(code_norm):
            cur.execute(
                "UPDATE codes_reinitialisation SET tentatives = tentatives + 1 WHERE id = %s",
                (otp_row["id"],),
            )
            conn.commit()
            raise HTTPException(status_code=400, detail="Code incorrect.")

        nouveau_hash = _hasher_secret(payload.nouveau_mot_de_passe)
        cur.execute(
            "UPDATE utilisateurs SET mot_de_passe_hash = %s WHERE id = %s",
            (nouveau_hash, user["id"]),
        )
        cur.execute(
            "UPDATE codes_reinitialisation SET utilise = 1 WHERE id = %s",
            (otp_row["id"],),
        )
        conn.commit()
        return {"ok": True, "message": "Mot de passe mis à jour avec succès."}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur réinitialisation : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.get("/admin/comptes")
def lister_comptes_admin(admin_id: Optional[int] = None, x_admin_id: Optional[int] = Header(default=None)):
    effectif_admin_id = admin_id or x_admin_id
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        _verifier_admin(cur, effectif_admin_id)

        cur.execute(
            """
            SELECT
                COUNT(*) AS total_comptes,
                SUM(CASE WHEN est_bloque = 0 THEN 1 ELSE 0 END) AS comptes_actifs,
                SUM(CASE WHEN est_bloque = 1 THEN 1 ELSE 0 END) AS comptes_bloques
            FROM utilisateurs
            """
        )
        stats = cur.fetchone() or {}

        cur.execute(
            """
            SELECT id, nom_complet, email, fournisseur_auth, role, est_bloque, raison_blocage, cree_le, derniere_connexion
            FROM utilisateurs
            ORDER BY id DESC
            LIMIT 200
            """
        )
        comptes = cur.fetchall() or []

        signalements = []
        try:
            cur.execute(
                """
                SELECT id, utilisateur_id, email, categorie, gravite, extrait, statut, cree_le
                FROM signalements_admin
                ORDER BY id DESC
                LIMIT 100
                """
            )
            signalements = cur.fetchall() or []
        except Exception:
            signalements = []

        return {
            "ok": True,
            "stats": {
                "total_comptes": int(stats.get("total_comptes") or 0),
                "comptes_actifs": int(stats.get("comptes_actifs") or 0),
                "comptes_bloques": int(stats.get("comptes_bloques") or 0),
            },
            "comptes": comptes,
            "signalements": signalements,
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur chargement comptes admin : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/admin/comptes/blocage")
def changer_blocage_admin(payload: BlocageAdminRequest):
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        _verifier_admin(cur, payload.admin_id)

        if payload.bloquer and payload.cible_id == payload.admin_id:
            raise HTTPException(status_code=400, detail="Impossible de bloquer votre propre compte administrateur.")

        cur.execute("SELECT id FROM utilisateurs WHERE id = %s LIMIT 1", (payload.cible_id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Compte cible introuvable.")

        est_bloque_val = 1 if payload.bloquer else 0
        raison_val = payload.raison.strip() if (payload.bloquer and payload.raison) else None

        cur.execute(
            "UPDATE utilisateurs SET est_bloque = %s, raison_blocage = %s WHERE id = %s",
            (est_bloque_val, raison_val, payload.cible_id),
        )
        conn.commit()
        return {
            "ok": True,
            "cible_id": payload.cible_id,
            "est_bloque": est_bloque_val,
            "raison_blocage": raison_val,
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur blocage admin : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/admin/comptes/role")
def changer_role_admin(payload: RoleAdminRequest):
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        _verifier_admin(cur, payload.admin_id)

        cur.execute("SELECT id, email FROM utilisateurs WHERE id = %s LIMIT 1", (payload.cible_id,))
        cible = cur.fetchone()
        if not cible:
            raise HTTPException(status_code=404, detail="Compte cible introuvable.")

        role_val = "admin" if _est_email_admin(cible.get("email")) else payload.role
        cur.execute(
            "UPDATE utilisateurs SET role = %s WHERE id = %s",
            (role_val, payload.cible_id),
        )
        conn.commit()
        return {"ok": True, "cible_id": payload.cible_id, "role": role_val}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur rôle admin : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.post("/admin/signalements")
def enregistrer_signalement_admin(payload: SignalementCreateRequest):
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        email_declare = (payload.email or "").strip().lower()
        cur.execute("SELECT id, email FROM utilisateurs WHERE id = %s LIMIT 1", (payload.utilisateur_id,))
        user = cur.fetchone()
        email_effectif = (user.get("email") if user else None) or email_declare or "inconnu"

        extrait_propre = payload.message.strip()[:500]
        cur.execute(
            """
            INSERT INTO signalements_admin (utilisateur_id, email, categorie, gravite, extrait, statut)
            VALUES (%s, %s, %s, %s, %s, 'nouveau')
            """,
            (
                payload.utilisateur_id,
                email_effectif,
                payload.categorie.strip(),
                payload.gravite.strip() or "critique",
                extrait_propre,
            ),
        )
        conn.commit()
        sig_id = getattr(cur, "lastrowid", None)
        return {
            "ok": True,
            "signalement_id": sig_id,
            "utilisateur_id": payload.utilisateur_id,
            "categorie": payload.categorie.strip(),
            "statut": "nouveau",
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur enregistrement signalement : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.get("/admin/signalements")
def lister_signalements_admin(
    admin_id: Optional[int] = None,
    x_admin_id: Optional[int] = Header(default=None),
    limite: int = 100,
):
    effectif_admin_id = admin_id or x_admin_id
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        _verifier_admin(cur, effectif_admin_id)

        cur.execute(
            """
            SELECT id, utilisateur_id, email, categorie, gravite, extrait, statut, cree_le
            FROM signalements_admin
            ORDER BY id DESC
            LIMIT %s
            """,
            (max(1, min(limite, 300)),),
        )
        signalements = cur.fetchall() or []
        return {
            "ok": True,
            "signalements": signalements,
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur lecture signalements : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


@router.patch("/admin/signalements/statut")
def mettre_a_jour_statut_signalement(payload: SignalementStatutRequest):
    conn = _ouvrir_connexion_mysql()
    try:
        cur = _curseur_dict(conn)
        _verifier_admin(cur, payload.admin_id)

        cur.execute("SELECT id FROM signalements_admin WHERE id = %s LIMIT 1", (payload.signalement_id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Signalement introuvable.")

        cur.execute(
            "UPDATE signalements_admin SET statut = %s WHERE id = %s",
            (payload.statut, payload.signalement_id),
        )
        conn.commit()
        return {
            "ok": True,
            "signalement_id": payload.signalement_id,
            "statut": payload.statut,
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as exc:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur mise à jour statut signalement : {exc}")
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass