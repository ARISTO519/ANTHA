import re
from dataclasses import dataclass
from typing import List

from cerveau_ia.memoire import GestionnaireMemoire


@dataclass
class DecisionSecurite:
    autorise: bool
    confirmation_requise: bool
    niveau_risque: str
    raison: str


class ControleurSecurite:
    """Vérifie les permissions, détecte les actions sensibles et journalise."""

    MOTS_CLES_PAIEMENT: List[str] = [
        "payer",
        "paiement",
        "acheter",
        "achat",
        "virement",
        "carte bancaire",
        "facture",
        "regler",
        "régler",
        "abonnement",
    ]

    MOTS_CLES_SUPPRESSION: List[str] = [
        "supprimer definitivement",
        "supprimer définitivement",
        "effacer definitivement",
        "effacer définitivement",
        "supprimer le dossier",
        "supprimer ce fichier",
        "effacer le dossier",
        "effacer ce fichier",
        "supprime tout",
        "efface tout",
        "vide la corbeille",
        "vider la corbeille",
        "detruire",
        "détruire",
        "formater",
        "drop table",
        "delete from",
        "rm -rf",
    ]

    MOTS_CLES_AUTOMATISATION: List[str] = [
        "ouvre",
        "ouvrir",
        "ferme",
        "fermer",
        "copie",
        "copier",
        "deplace",
        "déplace",
        "modifie",
        "modifier",
        "execute",
        "exécute",
        "clique",
        "tape",
        "navigue",
    ]

    def __init__(self, memoire: GestionnaireMemoire) -> None:
        self.memoire = memoire

    @staticmethod
    def _contient_terme(texte_min: str, termes: List[str]) -> bool:
        for terme in termes:
            t = terme.strip().lower()
            if not t:
                continue
            if " " in t or "-" in t:
                if t in texte_min:
                    return True
            else:
                if re.search(rf"\b{re.escape(t)}\b", texte_min):
                    return True
        return False

    def analyser_demande(
        self,
        utilisateur_id: int,
        texte: str,
        automatisation_active: bool = True,
        tache_id: int | None = None,
    ) -> DecisionSecurite:
        texte_min = (texte or "").lower().strip()

        # 1. Vérification paiement (confirmation obligatoire)
        if self._contient_terme(texte_min, self.MOTS_CLES_PAIEMENT):
            decision = DecisionSecurite(
                autorise=True,
                confirmation_requise=True,
                niveau_risque="critique",
                raison="Action financière ou paiement détecté : confirmation explicite de l'utilisateur requise.",
            )
            self._log(utilisateur_id, tache_id, "DEMANDE_PAIEMENT", decision, texte)
            return decision

        # 2. Vérification suppression définitive / action destructive (confirmation obligatoire)
        if self._contient_terme(texte_min, self.MOTS_CLES_SUPPRESSION):
            decision = DecisionSecurite(
                autorise=True,
                confirmation_requise=True,
                niveau_risque="critique",
                raison="Action destructive ou suppression détectée : confirmation explicite de l'utilisateur requise.",
            )
            self._log(utilisateur_id, tache_id, "DEMANDE_SUPPRESSION", decision, texte)
            return decision

        # 3. Vérification des droits d'automatisation selon l'offre (ex. FREE vs PRO/PREMIUM/BUSINESS)
        besoin_automatisation = self._contient_terme(texte_min, self.MOTS_CLES_AUTOMATISATION)
        if besoin_automatisation and not automatisation_active:
            decision = DecisionSecurite(
                autorise=False,
                confirmation_requise=False,
                niveau_risque="moyen",
                raison="L'automatisation n'est pas activée sur l'offre actuelle de l'utilisateur.",
            )
            self._log(utilisateur_id, tache_id, "AUTOMATISATION_BLOQUEE", decision, texte)
            return decision

        # 4. Action standard autorisée
        niveau = "moyen" if besoin_automatisation else "faible"
        decision = DecisionSecurite(
            autorise=True,
            confirmation_requise=False,
            niveau_risque=niveau,
            raison="Action autorisée selon les règles de sécurité et l'offre active.",
        )
        self._log(utilisateur_id, tache_id, "ANALYSE_STANDARD", decision, texte)
        return decision

    def _log(
        self,
        utilisateur_id: int,
        tache_id: int | None,
        action: str,
        decision: DecisionSecurite,
        details: str,
    ) -> None:
        try:
            self.memoire.enregistrer_journal_securite(
                utilisateur_id=utilisateur_id,
                tache_id=tache_id,
                action=action,
                niveau_risque=decision.niveau_risque,
                confirmee=False,
                details=f"{decision.raison} | Commande: {(details or '')[:300]}",
            )
        except Exception:
            # Ne bloque pas le flux principal si l'écriture du log échoue
            pass