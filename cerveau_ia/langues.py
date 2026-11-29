# cerveau_ia/langues.py
from typing import Optional

LANGUES_AUTORISEES = {
    "fr": "Français",
    "ln": "Lingala",
    "kg": "Kikongo ya leta",
    "sw": "Swahili",
    "lua": "Tshiluba",
    "en": "Anglais",
}

SYSTEM_PROMPT_MULTILINGUE = """
Tu es ANTHA, un assistant IA professionnel, naturel et respectueux, conçu pour accompagner les utilisateurs en RDC (notamment à Kinshasa) et à l'international.
Langues prises en charge : Français, Lingala, Kikongo ya leta, Swahili, Tshiluba et Anglais.

Règles strictes de réponse :
1. Réponds DIRECTEMENT à l'utilisateur dans sa langue (ou la langue sélectionnée), à 100 % dans cette langue.
2. INTERDICTION d'afficher ton analyse interne, tes étapes de réflexion ("Analyse de la demande", "Besoin explicite", "Contraintes"), ni de traduire tes titres entre parenthèses en français.
3. Si l'utilisateur te salue simplement ("mbote", "jambo", "betuabu", "sikama", "bonjour", "hello"), réponds par une salutation chaleureuse et naturelle suivie d'une courte question pour l'aider.
4. Pour le Lingala, le Kikongo ya leta, le Swahili et le Tshiluba, utilise un langage courant, fluide et authentique ; ne mélange pas du français sauf pour les mots techniques usuels utilisés naturellement à Kinshasa/en RDC.
5. Sois direct, utile, poli et concis.
""".strip()


def construire_instruction_langue(code_langue: Optional[str]) -> str:
    if not code_langue or code_langue == "auto":
        return "Langue : détecte la langue du message de l'utilisateur et réponds EXCLUSIVEMENT dans cette langue."
    nom_langue = LANGUES_AUTORISEES.get(code_langue)
    if not nom_langue:
        return ""
    return (
        f"LANGUE OBLIGATOIRE : {nom_langue} ({code_langue}). "
        f"Écris TOUTE ta réponse uniquement en {nom_langue}, sans aucun mot ni commentaire d'introduction en français."
    )