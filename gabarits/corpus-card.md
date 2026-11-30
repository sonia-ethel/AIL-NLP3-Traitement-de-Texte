# Carte de corpus : TextLab

Décrit le corpus tel que vous l'avez reçu, puis tel que vous l'avez préparé. En NLP, la moitié des mauvaises surprises tient dans ce document : la donnée textuelle est sale par nature, et les fuites y sont plus discrètes qu'ailleurs.

## Origine et périmètre

| | |
| --- | --- |
| Source | Export de l'outil de tickets du support de Véloce Services (fictif, textes synthétiques). Tickets reçus par mail, chat et téléphone (retranscrits) |
| Nombre de documents annotés | 3 060 (`tickets.csv`, tickets de mars à mai) |
| Nombre de documents à classer | 800 (`tickets_a_classer.csv`, tickets de juin, sans étiquette) |
| Canaux représentés | mail 1 821 (59,5 %), chat 929 (30,4 %), téléphone 310 (10,1 %) |
| Longueur : min / médiane / max | 0 / 149 / 453 caractères (moyenne 156) |
| Langue(s) | Français majoritaire. Anglais probable dans 2,8 % des messages (indice du script, à confirmer à la lecture) |

## Cible

| | |
| --- | --- |
| Tâche retenue | Classification de texte : prédire la catégorie d'un ticket (équipe de destination). Priorité : à décider |
| Colonne cible | `categorie` (principale), `priorite` (secondaire) |
| Nombre de classes | 6 catégories après normalisation (26 écritures différentes dans le fichier brut) ; 3 priorités |
| Répartition | acces 870 (28,4 %), logiciel 669 (21,9 %), reseau 563 (18,4 %), materiel 442 (14,4 %), demande 309 (10,1 %), facturation 207 (6,8 %), après normalisation de 26 écritures (espaces, casse, accents) |

Si vous traitez la priorité en plus de la catégorie, dites si vous en faites deux tâches séparées ou une seule, et pourquoi.

À faire.

## Colonnes disponibles et risque de fuite

| Colonne | Disponible à l'arrivée du ticket ? | Retenue ? | Pourquoi |
| --- | --- | --- | --- |
| id | Oui | Non (gardée comme identifiant) | Sert à identifier le ticket et à écrire `predictions.csv`, mais ne dit rien de son contenu |
| date | Oui | Non (gardée pour le nettoyage et le split) | Aide à repérer les doublons (même ticket renvoyé à des dates différentes). Comme variable : entraînement sur mars à mai, prédiction sur juin, période jamais vue |
| canal | Oui | À vérifier | Connu à l'arrivée, mais son lien avec la catégorie et la priorité n'est pas encore mesuré |
| sujet | Oui | Oui | Objet saisi par le demandeur, premier indice sur le contenu. Liste fermée de 69 valeurs (les mêmes en juin), 21 caractères au maximum. Attention : 130 sujets vides, et des sujets peu informatifs (« Re: », « Fwd: », « Question », « Aide ») |
| message | Oui | Oui, **dans sa version anonymisée** (`message_anon`) | Texte du ticket, source principale pour prédire les deux cibles. Le message d'origine n'est pas conservé dans les fichiers préparés |
| file_attribuee | Non | Non | Fuite : remplie par le support après le routage, donne déjà la catégorie (codes NET, APP, IAM...). Absente du jeu à classer. **Retirée** des fichiers préparés pour qu'aucun code ne puisse l'utiliser par accident |
| categorie | Non | Cible principale | C'est ce qu'on prédit |
| priorite | Non | Cible secondaire | C'est ce qu'on prédit |

## Qualité du texte

Lecture d'un échantillon à faire **après anonymisation** (au moins 30 messages). Indices du script de prise en main et mesures du notebook, en part des messages :

| Phénomène | Fréquence estimée | Effet attendu sur la tâche |
| --- | --- | --- |
| Fautes et abréviations | À estimer à la lecture. Déjà observées pendant l'anonymisation : formules de politesse mal écrites (bonour, mercii, cdlt, jne, juskà...) | |
| Messages très courts | 59 messages de moins de 15 caractères, dont des messages vides (longueur min 0) | |
| Copies de logs ou de traces | À estimer à la lecture | |
| Signatures et citations en réponse | Fil cité (lignes commençant par `>`) : 3,9 %. Signatures fréquentes (nom, mail, téléphone, matricule), masquées par l'anonymisation | |
| Mélange de langues | Anglais probable : 2,8 % | |
| Restes de HTML | 5,5 % (retirés par le prétraitement) | |
| Messages tout en majuscules | 2,1 % selon le script ; 99 messages (3,2 %) et 24 en juin (3,0 %) avec notre critère (plus de 80 % de lettres en majuscules) | spaCy y rate les noms (traité dans l'anonymisation) |
| Messages tout en minuscules | 438 messages (14,3 %) et 88 en juin (11,0 %), moins de 2 % de lettres en majuscules | spaCy y rate les noms (traité dans l'anonymisation) |
| Messages strictement identiques | 181 | |
| Sujets vides | 130 | |

## Données personnelles

Toute l'anonymisation est détaillée dans le journal de prétraitement. Recette unique (`anonymiser_tout`) appliquée aux deux fichiers. Occurrences indiquées sous la forme mars-mai / juin.

| Type de donnée | Présent ? | Traitement appliqué | Vérification |
| --- | --- | --- | --- |
| Noms | Oui, partout dans le message (signatures, mais aussi après « collègue », « de »...). Pas de format reconnaissable par une regex | spaCy `fr_core_news_md` 3.8.0 (entités `PER`, liste d'exclusion, règle « salle »), puis annuaire des noms masqué quelle que soit la casse, nom de famille après `<NOM>`, et mots inconnus dans les messages en majuscules → `<NOM>`. 1 359 / 331 occurrences | Filets (lignes « Prénom Nom » : 0 ; `<NOM>` + mot à majuscule : seulement des fausses alertes) et lecture ciblée de 44 messages (24 en majuscules, 20 en minuscules) : 0 nom restant. Vérification par échantillon : limites dans le journal |
| Adresses e-mail | Oui, 20,9 % des messages (641) | Regex → `<EMAIL>`, y compris l'adresse du support. 675 / 184 adresses | 0 `@` restant dans les deux fichiers |
| Numéros de téléphone | Oui, 15,0 % des messages | Regex (mobiles 06 et 07) → `<TEL>`. 459 / 116 | Filet large : mêmes numéros avant, 0 après |
| Identifiants de compte | Matricules `EMP-xxxxx` : 10,1 % des messages | Regex → `<MATRICULE>`. 308 / 76 | Filet large : mêmes matricules avant, 0 après |
| Adresses postales | Oui (119 messages avec code postal) | Regex (numéro, voie, nom, code postal, ville) → `<ADRESSE>`. 119 / 24 | Filet code postal : mêmes adresses avant, 0 après |
| Sujet du ticket | Non | Aucun | Les 69 valeurs possibles relues une par une, filets à 0 |
| Noms de salles (Curie, Turing, Hopper) et dossier « Juridique » | Ce ne sont pas des personnes | Conservés | Contexte vérifié à la lecture |

## Splits

| | Effectif | Répartition des classes | Stratifié sur |
| --- | --- | --- | --- |
| Entraînement | | | |
| Validation | | | |
| Test | | | |

À faire.

## Ce que ce corpus ne permet pas de dire

À faire.