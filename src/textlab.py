"""TextLab : boîte à outils du projet (fonctions utilisées par les notebooks)."""
import unicodedata

CATEGORIES = ["acces", "logiciel", "reseau", "materiel", "demande", "facturation"]


def sans_accents(texte):
    """Retire les accents : 'Réseau' -> 'Reseau'."""
    decompose = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def normaliser_categorie(valeur):
    """Ramène une catégorie écrite n'importe comment à sa forme officielle."""
    return sans_accents(valeur.strip().lower())


import re

MOTIF_EMAIL = r"[\w.-]+@[\w.-]+\.\w+"


def masquer_emails(texte):
    """Remplace chaque adresse mail par l'étiquette <EMAIL>."""
    return re.sub(MOTIF_EMAIL, "<EMAIL>", texte)
