import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import pymysql
from dotenv import load_dotenv

# Charge le fichier .env situé à la racine du projet ANTHA
RACINE_PROJET = Path(__file__).resolve().parent.parent
load_dotenv(RACINE_PROJET / ".env")


class GestionnaireMemoire:
    """Gère la connexion MySQL (Laragon), l'historique, les tâches et les logs."""

    def __init__(self) -> None:
        self.host = os.getenv("DB_HOST", "127.0.0.1")
        self.port = int(os.getenv("DB_PORT", "3306"))
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "")
        self.database = os.getenv("DB_NAME", "antha_db")

    def obtenir_connexion(self) -> pymysql.connections.Connection:
        """Ouvre une nouvelle connexion vers MySQL dans Laragon."""
        return pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )

    # Alias de compatibilité si un appelant utilise _connecter()
    _connecter = obtenir_connexion

    def tester_connexion(self) -> bool:
        """Vérifie que MySQL répond bien."""
        conn = None
        try:
            conn = self.obtenir_connexion()
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                row = cur.fetchone()
            return bool(row and row.get("ok") == 1)
        except Exception:
            return False
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    def obtenir_utilisateur(self, utilisateur_id: int = 1) -> Optional[Dict[str, Any]]:
        """Récupère l'utilisateur ainsi que son offre d'abonnement."""
        sql = """
            SELECT
                u.id,
                u.nom,
                u.email,
                u.mode_prefere,
                o.code AS offre_code,
                o.nom AS offre_nom,
                o.limite_taches_jour,
                o.automatisation_active,
                o.multi_utilisateurs
            FROM utilisateurs u
            JOIN offres o ON u.offre_id = o.id
            WHERE u.id = %s
            LIMIT 1
        """
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (utilisateur_id,))
                return cur.fetchone()
        finally:
            conn.close()

    def ajouter_message_memoire(
        self,
        utilisateur_id: int,
        role: str,
        contenu: str,
    ) -> int:
        """Enregistre un message (utilisateur, antha ou systeme) dans la mémoire."""
        sql = """
            INSERT INTO memoire (utilisateur_id, role, contenu)
            VALUES (%s, %s, %s)
        """
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (utilisateur_id, role, contenu))
                return int(cur.lastrowid)
        finally:
            conn.close()

    def lire_historique_recent(
        self,
        utilisateur_id: int,
        limite: int = 10,
    ) -> List[Dict[str, Any]]:
        """Récupère les derniers messages de la mémoire dans l'ordre chronologique."""
        sql = """
            SELECT id, role, contenu, cree_le
            FROM memoire
            WHERE utilisateur_id = %s
            ORDER BY id DESC
            LIMIT %s
        """
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (utilisateur_id, limite))
                lignes = cur.fetchall()
            lignes.reverse()
            return lignes
        finally:
            conn.close()

    def effacer_memoire_utilisateur(self, utilisateur_id: int) -> int:
        """Supprime l'historique mémoire d'un utilisateur et retourne le nombre de lignes supprimées."""
        sql = "DELETE FROM memoire WHERE utilisateur_id = %s"
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (utilisateur_id,))
                return int(cur.rowcount)
        finally:
            conn.close()

    def creer_tache(
        self,
        utilisateur_id: int,
        objectif: str,
        plan: Optional[List[Dict[str, Any]]] = None,
        statut: str = "en_attente",
    ) -> int:
        """Crée une nouvelle tâche dans la table taches."""
        sql = """
            INSERT INTO taches (utilisateur_id, objectif, plan_json, statut)
            VALUES (%s, %s, %s, %s)
        """
        plan_str = json.dumps(plan, ensure_ascii=False) if plan is not None else None
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (utilisateur_id, objectif, plan_str, statut))
                return int(cur.lastrowid)
        finally:
            conn.close()

    def mettre_a_jour_tache(
        self,
        tache_id: int,
        statut: str,
        resultat: Optional[str] = None,
        plan: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Met à jour le statut, le plan ou le résultat d'une tâche."""
        sql = """
            UPDATE taches
            SET statut = %s,
                resultat = COALESCE(%s, resultat),
                plan_json = COALESCE(%s, plan_json)
            WHERE id = %s
        """
        plan_str = json.dumps(plan, ensure_ascii=False) if plan is not None else None
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (statut, resultat, plan_str, tache_id))
        finally:
            conn.close()

    def enregistrer_journal_securite(
        self,
        utilisateur_id: int,
        action: str,
        niveau_risque: str = "faible",
        confirmee: bool = False,
        details: Optional[str] = None,
        tache_id: Optional[int] = None,
    ) -> int:
        """Enregistre une action dans journal_securite."""
        sql = """
            INSERT INTO journal_securite
                (utilisateur_id, tache_id, action, niveau_risque, confirmee, details)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        conn = self.obtenir_connexion()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        utilisateur_id,
                        tache_id,
                        action,
                        niveau_risque,
                        1 if confirmee else 0,
                        details,
                    ),
                )
                return int(cur.lastrowid)
        finally:
            conn.close()