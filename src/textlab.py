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


# Mots que spaCy prend pour des personnes alors que ce sont des formules (observés le 23/11)
MOTS_PAS_NOMS = {"bonjour", "re-bonjour", "bonne", "bonne journee", "cordialement", "cdlt", "mrci", "jne"}


def est_un_vrai_nom(ent):
    """Garde une entité PER de spaCy sauf si c'est une formule de politesse ou un nom de salle."""
    if ent.label_ != "PER":
        return False
    if sans_accents(ent.text.strip().lower()) in MOTS_PAS_NOMS:
        return False
    if ent.start > 0 and ent.doc[ent.start - 1].lower_ == "salle":
        return False
    return True


def masquer_noms(doc):
    """Remplace les vrais noms d'un texte déjà analysé par spaCy par <NOM>."""
    texte = doc.text
    for ent in reversed(doc.ents):
        if est_un_vrai_nom(ent):
            texte = texte[:ent.start_char] + "<NOM>" + texte[ent.end_char:]
    return texte


def retirer_html(texte):
    """Remplace les balises HTML (<br>, </div>...) et &nbsp; par un espace.
    Les balises HTML sont en minuscules : nos étiquettes (<EMAIL>, <NOM>...) ne sont pas touchées."""
    texte = re.sub(r"</?[a-z][a-z0-9]*\b[^>]*>", " ", texte)
    return texte.replace("&nbsp;", " ")


def masquer_formats(texte):
    """Applique les masquages à format fixe puis retire le HTML (tout ce qui se fait avant spaCy)."""
    texte = masquer_emails(texte)
    texte = masquer_telephones(texte)
    texte = masquer_matricules(texte)
    texte = masquer_adresses(texte)
    return retirer_html(texte)


def anonymiser(textes, nlp):
    """Anonymise une liste de textes avec toute la chaîne : formats fixes, HTML, puis noms via spaCy."""
    avant_spacy = [masquer_formats(t) for t in textes]
    docs = nlp.pipe(avant_spacy)
    return [masquer_noms(doc) for doc in docs]
