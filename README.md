# TextLab — starter

Ce dossier vous fait démarrer en dix minutes. Il ne contient ni pipeline ni modèle : la démarche est le travail attendu.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download fr_core_news_md
```

Figez les versions que vous utilisez réellement (`pip freeze > requirements.lock`) : c'est une des conditions de la reproductibilité de votre dossier. Si vous mobilisez un modèle pré-entraîné (embeddings, transformer), notez son nom et sa version exacte au même endroit.

## Premier contact avec le corpus

```bash
python3 prise_en_main.py
```

Le script lit `corpus/tickets.csv` et `corpus/tickets_a_classer.csv` et affiche classes, canaux, longueurs, doublons, indices de bruit et de données personnelles, mots fréquents par catégorie, puis dix messages à lire en entier. Lisez la sortie avant d'écrire une ligne de nettoyage, puis reportez vos constats dans la carte de corpus (`gabarits/corpus-card.md`, fournie avec le sujet).

La description du corpus est dans `corpus/description-corpus.md`. Elle dit ce que le corpus est censé contenir, pas ce qu'il contient.

## Les données personnelles d'abord

Les messages contiennent des noms, des adresses mail, des numéros de téléphone, des matricules, parfois une adresse postale. Ce sont des données synthétiques, mais le module vous demande de les traiter comme si elles étaient réelles : **aucun message ne sort de votre machine tant qu'il n'est pas anonymisé**, et votre journal de prétraitement dit comment vous les avez détectées, ce que vous avez remplacé, et ce que vous avez probablement raté. C'est la première étape, avant toute tokenisation.

## Ce qu'on attend de votre organisation

Notebook ou scripts, à votre convenance, à trois conditions :

- une commande documentée rejoue tout de bout en bout, de l'export brut aux prédictions ;
- les graines aléatoires sont fixées et visibles ;
- les splits sont posés **avant** tout apprentissage de vocabulaire ou de vectoriseur, et ne bougent plus.

```
textlab/
├── data/            # le corpus fourni, jamais modifié à la main
├── notebooks/       # exploration, une trace par étape
├── src/             # anonymisation, nettoyage, représentation, modèles, évaluation
├── outputs/         # métriques, exemples d'erreurs, predictions.csv
├── requirements.txt
└── README.md        # commandes de lancement, décisions, limites
```

## Le fichier de prédictions

Les tickets de `corpus/tickets_a_classer.csv` n'ont pas d'étiquette. Vous produisez `outputs/predictions.csv` avec les colonnes `id` et `categorie` (et `priorite` si vous la traitez), une ligne par ticket. Ce fichier fait partie du dossier de preuves : c'est sur lui qu'on vérifie que votre pipeline tient sur des tickets qu'il n'a jamais vus, avec seulement ce qui est connu à leur réception.
