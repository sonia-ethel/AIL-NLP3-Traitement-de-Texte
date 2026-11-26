"""TextLab : boîte à outils du projet (fonctions utilisées par les notebooks)."""
import re
import unicodedata

CATEGORIES = ["acces", "logiciel", "reseau", "materiel", "demande", "facturation"]


def sans_accents(texte):
    """Retire les accents : 'Réseau' -> 'Reseau'."""
    decompose = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def normaliser_categorie(valeur):
    """Ramène une catégorie écrite n'importe comment à sa forme officielle."""
    return sans_accents(valeur.strip().lower())


# ---------- Anonymisation : données à format fixe ----------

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


# ---------- Anonymisation : noms (spaCy) ----------

# Mots pris pour des noms alors que ce n'en sont pas (observés le 23/11 et le 26/11)
MOTS_PAS_NOMS = {"bonjour", "re-bonjour", "bonne", "bonne journee", "cordialement", "cdlt", "mrci", "jne",
                 "matricule", "petit", "thanks", "juridique"}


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


def anonymiser(textes, nlp):
    """Anonymise une liste de textes avec toute la chaîne : formats fixes, HTML, puis noms via spaCy."""
    avant_spacy = [masquer_formats(t) for t in textes]
    return [masquer_noms(doc) for doc in nlp.pipe(avant_spacy)]


# ---------- Anonymisation : casse des messages (26/11) ----------

SEUIL_MAJUSCULES = 0.8
SEUIL_MINUSCULES = 0.02
# Un mot = une suite de lettres, sauf l'intérieur de nos étiquettes (<NOM>, <EMAIL>...)
MOT = r"(?<!<)\b[^\W\d_]+\b(?!>)"
MOT_MAJ = r"[A-ZÀ-Ý][a-zà-ÿ'-]+"


def part_majuscules(texte):
    """Part des lettres en majuscules dans un texte, sans compter nos étiquettes (<NOM>, <EMAIL>...)."""
    sans_etiquettes = re.sub(r"<[A-Z]+>", "", texte)
    lettres = [c for c in sans_etiquettes if c.isalpha()]
    return sum(c.isupper() for c in lettres) / len(lettres) if lettres else 0


def bien_ecrit(texte):
    """Vrai si le message n'est ni tout en majuscules, ni tout en minuscules."""
    return SEUIL_MINUSCULES <= part_majuscules(texte) <= SEUIL_MAJUSCULES


def normaliser_mot(mot):
    """Forme de comparaison d'un mot : minuscules, sans accents."""
    return sans_accents(mot.lower())


def fusionner_noms(texte):
    """Fusionne les <NOM> qui se suivent sur une ligne (prénom + nom) en un seul <NOM>."""
    return re.sub(r"<NOM>(?:[ \t]+<NOM>)+", "<NOM>", texte)


def construire_annuaire(textes, nlp):
    """Annuaire des noms repérés dans les messages bien écrits : entités PER de spaCy, mot à majuscule
    après un <NOM>, lignes 'Prénom Nom'. Sans les mots vus en minuscules ni les exclusions."""
    bien_ecrits = [t for t in (masquer_formats(t) for t in textes) if bien_ecrit(t)]
    vus_en_minuscules = {normaliser_mot(m) for t in bien_ecrits for m in re.findall(MOT, t) if m.islower()}

    candidats = []
    for doc in nlp.pipe(bien_ecrits):
        for ent in doc.ents:
            if est_un_vrai_nom(ent):
                candidats += [m for m in re.findall(MOT, ent.text) if m[0].isupper()]
        texte = masquer_noms(doc)
        candidats += re.findall(r"<NOM>[ \t]+(" + MOT_MAJ + ")", texte)
        for prenom, nom in re.findall(r"(?m)^[ \t]*(" + MOT_MAJ + ") (" + MOT_MAJ + r")[ \t]*$", texte):
            candidats += [prenom, nom]

    noms = {normaliser_mot(m) for c in candidats for m in re.findall(MOT, c) if len(m) > 1}
    return noms - vus_en_minuscules - MOTS_PAS_NOMS


def masquer_annuaire(texte, annuaire):
    """Remplace par <NOM> chaque mot présent dans l'annuaire, quelle que soit sa casse."""
    texte = re.sub(MOT, lambda m: "<NOM>" if normaliser_mot(m.group()) in annuaire else m.group(), texte)
    return fusionner_noms(texte)


def vocabulaire_courant(textes_anonymises):
    """Mots des messages bien écrits déjà anonymisés : les noms y sont déjà devenus <NOM>."""
    return {normaliser_mot(m) for t in textes_anonymises if bien_ecrit(t) for m in re.findall(MOT, t)}


def masquer_mots_inconnus(texte, vocabulaire):
    """Remplace par <NOM> chaque mot absent du vocabulaire courant (le 'badge')."""
    texte = re.sub(MOT, lambda m: m.group() if normaliser_mot(m.group()) in vocabulaire else "<NOM>", texte)
    return fusionner_noms(texte)

def anonymiser_tout(listes_de_textes, nlp):
    """Recette complète, appliquée à plusieurs fichiers ensemble :
    1. anonymiser (formats, HTML, spaCy) ; 2. annuaire des noms partout, puis nom de famille après <NOM> ;
    3. badge dans les messages en majuscules. Renvoie la liste des résultats (un par fichier) et l'annuaire."""
    tous = [t for textes in listes_de_textes for t in textes]
    annuaire = construire_annuaire(tous, nlp)
    mots_vides = {normaliser_mot(w) for w in nlp.Defaults.stop_words}
    resultats = [[masquer_apres_nom(masquer_annuaire(t, annuaire), mots_vides) for t in anonymiser(textes, nlp)]
                 for textes in listes_de_textes]
    vocabulaire = vocabulaire_courant([t for r in resultats for t in r])
    resultats = [[masquer_mots_inconnus(t, vocabulaire) if part_majuscules(t) > SEUIL_MAJUSCULES else t
                  for t in r] for r in resultats]
    return resultats, annuaire

def masquer_apres_nom(texte, mots_vides):
    """Masque le mot qui suit un <NOM> (nom de famille laissé par spaCy), écrit 'Dupont' ou 'DUPONT',
    sauf mot vide ou exclusion."""
    def remplacer(m):
        mot = normaliser_mot(m.group(1))
        return m.group(0) if mot in mots_vides or mot in MOTS_PAS_NOMS else "<NOM> <NOM>"
    motif = r"<NOM>[ \t]*(" + MOT_MAJ + r"|[A-ZÀ-Ý]{2,})"
    return fusionner_noms(re.sub(motif, remplacer, texte))
