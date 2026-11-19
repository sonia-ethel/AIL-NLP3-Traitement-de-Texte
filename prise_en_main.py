#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TextLab — prise en main du corpus.

Charge les deux fichiers fournis et affiche ce qu'il faut regarder avant de
nettoyer quoi que ce soit : volumes, classes, longueurs, doublons, messages
vides, canaux, et un échantillon de messages à lire. Il n'anonymise rien, ne
nettoie rien et n'entraîne rien : c'est le point de départ de votre carte de
corpus, pas un livrable.

Usage : python3 prise_en_main.py [chemin du dossier corpus]
"""
import re
import sys
from pathlib import Path

import pandas as pd

DOSSIER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "corpus"

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 120)

train = pd.read_csv(DOSSIER / "tickets.csv", keep_default_na=False)
score = pd.read_csv(DOSSIER / "tickets_a_classer.csv", keep_default_na=False)
print(f"tickets.csv           : {len(train)} lignes × {len(train.columns)} colonnes")
print(f"tickets_a_classer.csv : {len(score)} lignes × {len(score.columns)} colonnes")
print(f"colonnes absentes du jeu à classer : {sorted(set(train.columns) - set(score.columns))}")

print("\n=== Catégories telles qu'écrites ===")
print(train["categorie"].value_counts().to_string())
print("\n=== Priorités ===")
print(train["priorite"].value_counts().to_string())
print("\n=== Canaux ===")
print(train["canal"].value_counts().to_string())

longueur = train["message"].str.len()
print("\n=== Longueur des messages (caractères) ===")
print(longueur.describe().round(0).to_string())
print(f"\nmessages de moins de 15 caractères : {(longueur < 15).sum()}")
print(f"messages strictement identiques    : {train['message'].duplicated().sum()}")
print(f"sujets vides                        : {(train['sujet'].str.strip() == '').sum()}")

print("\n=== Indices de bruit (part des messages) ===")
motifs = {
    "restes de HTML": r"<[a-z]+>|&nbsp;",
    "fil cité (lignes commençant par >)": r"^>",
    "tout en majuscules": None,
    "adresse mail": r"[\w.-]+@[\w.-]+\.\w+",
    "numéro de téléphone": r"\b0[67](?: \d{2}){4}\b",
    "matricule": r"EMP-\d{5}",
    "mot d'urgence": r"(?i)urgent|bloqu|impossible de travailler|priorit",
    "anglais probable": r"\b(?:the|can't|please|thanks|since)\b",
}
for nom, motif in motifs.items():
    if motif is None:
        part = train["message"].map(lambda m: len(m) > 20 and m == m.upper()).mean()
    else:
        part = train["message"].str.contains(motif, regex=True, flags=re.M).mean()
    print(f"  {nom:36s} {part:6.1%}")

print("\n=== Mots les plus fréquents par catégorie (brut, sans nettoyage) ===")
mots_vides = set("le la les de des du un une et à a en pour pas ne je mon ma mes est sur ce que qui il elle vous nous plus au dans depuis avec".split())
for cat, g in train.groupby(train["categorie"].str.strip().str.lower()):
    mots = pd.Series(" ".join(g["message"]).lower().split()).str.strip(".,;:!?()<>")
    mots = mots[(mots.str.len() > 3) & ~mots.isin(mots_vides)]
    print(f"  {cat:12s} {', '.join(mots.value_counts().head(8).index)}")

print("\n=== Dix messages au hasard, à lire en entier ===")
for _, r in train.sample(10, random_state=1).iterrows():
    print(f"\n--- {r['id']} · {r['canal']} · {r['sujet']!r} · {r['categorie']} / {r['priorite']}\n{r['message']}")

print("\nProchaine étape : remplir la carte de corpus (gabarits/corpus-card.md) — et décider ce que vous faites des données personnelles avant tout le reste.")
