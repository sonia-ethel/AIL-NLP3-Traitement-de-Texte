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


MOTIF_TEL = r"\b0[67](?: \d{2}){4}\b"


def masquer_telephones(texte):
    """Remplace chaque numéro de mobile (06 ou 07, par paires séparées d'espaces) par <TEL>."""
    return re.sub(MOTIF_TEL, "<TEL>", texte)


MOTIF_MATRICULE = r"EMP-\d{5}"


def masquer_matricules(texte):
    """Remplace chaque matricule (EMP- suivi de 5 chiffres) par <MATRICULE>."""
    return re.sub(MOTIF_MATRICULE, "<MATRICULE>", texte)


VOIES = r"(?i:rue|avenue|av\.|boulevard|bd|chemin|place|all[ée]e|impasse|route|quai|cours)"
MOTIF_ADRESSE = (r"\b\d{1,4}(?:\s?(?:bis|ter))?,?\s+" + VOIES
                 + r"\s+[^,<\n]+?,\s*\d{5}\s+[A-ZÀ-Ý][\wÀ-ÿ'-]*(?:[ -][A-ZÀ-Ý][\wÀ-ÿ'-]*)*")


def masquer_adresses(texte):
    """Remplace chaque adresse postale (numéro, voie, nom, code postal, ville) par <ADRESSE>."""
    return re.sub(MOTIF_ADRESSE, "<ADRESSE>", texte)
