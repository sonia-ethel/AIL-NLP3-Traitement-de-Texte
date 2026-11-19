# Carte de corpus — TextLab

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
| Répartition | acces 870 (28,4 %), logiciel 669 (21,9 %), reseau 563 (18,4 %), materiel 442 (14,4 %), demande 309 (10,1 %), facturation 207 (6,8 %), après normalisation de 26 écritures (espaces, casse, accents)|

Si vous traitez la priorité en plus de la catégorie, dites si vous en faites deux tâches séparées ou une seule, et pourquoi.

À faire.

## Colonnes disponibles et risque de fuite

| Colonne | Disponible à l'arrivée du ticket ? | Retenue ? | Pourquoi |
| --- | --- | --- | --- |
| id | Oui | Non (gardée comme identifiant) | Sert à identifier le ticket et à écrire `predictions.csv`, mais ne dit rien de son contenu |
| date | Oui | Non (gardée pour le nettoyage et le split) | Aide à repérer les doublons (même ticket renvoyé à des dates différentes). Comme variable : entraînement sur mars à mai, prédiction sur juin, période jamais vue |
| canal | Oui | À vérifier | Connu à l'arrivée, mais son lien avec la catégorie et la priorité n'est pas encore mesuré |
| sujet | Oui | Oui | Objet saisi par le demandeur, premier indice sur le contenu. Attention : 130 sujets vides |
| message | Oui | Oui | Texte du ticket, source principale pour prédire les deux cibles |
| file_attribuee | Non | Non | Fuite : remplie par le support après le routage, donne déjà la catégorie (codes NET, APP, IAM...). Absente du jeu à classer |
| categorie | Non | Cible principale | C'est ce qu'on prédit |
| priorite | Non | Cible secondaire | C'est ce qu'on prédit |

## Qualité du texte

Lecture d'un échantillon à faire **après anonymisation** (au moins 30 messages). Indices du script de prise en main, en part des messages :

| Phénomène | Fréquence estimée | Effet attendu sur la tâche |
| --- | --- | --- |
| Fautes et abréviations | À estimer à la lecture | |
| Messages très courts | 59 messages de moins de 15 caractères, dont des messages vides (longueur min 0) | |
| Copies de logs ou de traces | À estimer à la lecture | |
| Signatures et citations en réponse | Fil cité (lignes commençant par `>`) : 3,9 % | |
| Mélange de langues | Anglais probable : 2,8 % | |
| Restes de HTML | 5,5 % | |
| Messages tout en majuscules | 2,1 % | |
| Messages strictement identiques | 181 | |
| Sujets vides | 130 | |

## Données personnelles

| Type de donnée | Présent ? | Traitement appliqué | Vérification |
| --- | --- | --- | --- |
| Noms | Oui (cités par le README). Non comptés par le script : un nom n'a pas de format reconnaissable par une regex | À faire | À faire |
| Adresses e-mail | Oui, 20,9 % des messages | À faire | À faire |
| Numéros de téléphone | Oui, 15,0 % des messages | À faire | À faire |
| Identifiants de compte | Matricules `EMP-xxxxx` : 10,1 % des messages | À faire | À faire |
| Adresses postales | Citées par le README, non comptées par le script | À faire | À faire |

## Splits

| | Effectif | Répartition des classes | Stratifié sur |
| --- | --- | --- | --- |
| Entraînement | | | |
| Validation | | | |
| Test | | | |

À faire.

## Ce que ce corpus ne permet pas de dire

À faire.