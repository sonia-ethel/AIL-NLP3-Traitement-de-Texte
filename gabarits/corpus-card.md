# Carte de corpus : TextLab

Décrit le corpus tel que vous l'avez reçu, puis tel que vous l'avez préparé. En NLP, la moitié des mauvaises surprises tient dans ce document : la donnée textuelle est sale par nature, et les fuites y sont plus discrètes qu'ailleurs.

## Origine et périmètre

| | |
| --- | --- |
| Source | Export de l'outil de tickets du support de Véloce Services (fictif, textes synthétiques). Tickets reçus par mail, chat et téléphone (retranscrits) |
| Nombre de documents annotés | 3 060 (`tickets.csv`, tickets de mars à mai) ; 2 982 après retrait de 78 copies exactes |
| Nombre de documents à classer | 800 (`tickets_a_classer.csv`, tickets de juin, sans étiquette) |
| Canaux représentés | mail 1 821 (59,5 %), chat 929 (30,4 %), téléphone 310 (10,1 %) |
| Longueur : min / médiane / max | 0 / 149 / 453 caractères (moyenne 156) |
| Langue(s) | Français majoritaire. Anglais dans environ 3 % des messages (2,8 % selon le script, 2,9 % selon notre filet) |

## Cible

| | |
| --- | --- |
| Tâche retenue | Classification de texte : prédire la catégorie d'un ticket (équipe de destination). Priorité : tâche secondaire, séparée, si le temps le permet |
| Colonne cible | `categorie` (principale), `priorite` (secondaire) |
| Nombre de classes | 6 catégories après normalisation (26 écritures différentes dans le fichier brut) ; 3 priorités |
| Répartition | acces 870 (28,4 %), logiciel 669 (21,9 %), reseau 563 (18,4 %), materiel 442 (14,4 %), demande 309 (10,1 %), facturation 207 (6,8 %), après normalisation de 26 écritures (espaces, casse, accents) |

Si vous traitez la priorité en plus de la catégorie, dites si vous en faites deux tâches séparées ou une seule, et pourquoi.

Deux tâches séparées, chacune avec son modèle et sa métrique. La catégorie d'abord, pour avoir une brique mesurée de bout en bout. Une tâche unique sur le couple (catégorie, priorité) donnerait 18 classes, dont certaines très rares avec moins de 3 000 tickets.

## Colonnes disponibles et risque de fuite

| Colonne | Disponible à l'arrivée du ticket ? | Retenue ? | Pourquoi |
| --- | --- | --- | --- |
| id | Oui | Non (gardée comme identifiant) | Sert à identifier le ticket, à enregistrer les splits et à écrire `predictions.csv`, mais ne dit rien de son contenu |
| date | Oui | Non (gardée pour le nettoyage) | Comme variable : entraînement sur mars à mai, prédiction sur juin, période jamais vue |
| canal | Oui | À vérifier | Connu à l'arrivée, mais son lien avec la catégorie n'est pas encore mesuré |
| sujet | Oui | Oui | Objet saisi par le demandeur. Liste fermée de 69 valeurs (les mêmes en juin), 21 caractères au maximum. Indispensable quand le message est vide ou renvoie à l'objet (« cf. objet »). 130 sujets vides, et des sujets peu informatifs (« Re: », « RE: votre demande », « Question », « Urgent ») |
| message | Oui | Oui, **dans sa version anonymisée** (`message_anon`) | Texte du ticket, source principale. Le message d'origine n'est pas conservé dans les fichiers préparés |
| file_attribuee | Non | Non | Fuite : remplie par le support après le routage, donne déjà la catégorie (codes NET, APP, IAM...). Absente du jeu à classer. **Retirée** des fichiers préparés |
| categorie | Non | Cible principale | C'est ce qu'on prédit |
| priorite | Non | Cible secondaire | C'est ce qu'on prédit |

## Qualité du texte

Estimations sur le jeu d'entraînement (2 087 tickets) par des filets automatiques, sauf mention contraire. Un filet attrape aussi des fausses alertes : ce sont des ordres de grandeur.

| Phénomène | Fréquence estimée | Effet attendu sur la tâche |
| --- | --- | --- |
| Fautes et abréviations | Environ 29 % des tickets contiennent au moins un mot inconnu du modèle spaCy (bjr, jne, mrci, crashhes, thans...) | Un même mot écrit de plusieurs façons devient plusieurs colonnes. Plus de la moitié des mots du vocabulaire n'apparaissent que dans un seul ticket |
| Messages très courts | 56 messages de moins de 15 caractères, dont 18 vides ; environ 4 % des messages font moins de 40 caractères. Aucun ticket sans sujet ni message ; 3 avec un message court et pas de sujet | Quand le sujet est informatif (« VPN », « MFA »), il porte l'information. Sinon (« Urgent », « Re: »), le texte ne permet pas de trouver l'équipe |
| Copies de logs ou de traces | Environ 1 % (codes d'erreur, « error », « exception ») | Rares : effet probablement faible |
| Signatures et citations en réponse | Environ 41 % des messages contiennent une étiquette d'anonymisation (signature : nom, mail, téléphone, matricule) ; fil cité (lignes commençant par `>`) : 3,9 % | Les signatures ajoutent des mots sans lien avec l'équipe (`nom`, `email`, formules de politesse) |
| Mélange de langues | Anglais : environ 3 % | Les mots anglais ont leurs propres colonnes, avec peu d'exemples pour les apprendre |
| Restes de HTML | 5,5 % | Retirés au prétraitement |
| Messages tout en majuscules | 99 messages (3,2 %) et 24 en juin (3,0 %), plus de 80 % de lettres en majuscules | La tokenisation met tout en minuscules : la différence entre « URGENT » et « urgent » est perdue (à surveiller pour la priorité) |
| Messages tout en minuscules | 438 messages (14,3 %) et 88 en juin (11,0 %) | Aucun effet sur la représentation (déjà en minuscules) ; effet traité pour l'anonymisation |
| Messages strictement identiques | 181 copies en trop sur le message seul (260 tickets, 79 textes) ; 110 sur sujet + message. Ce sont surtout des relances (« ok merci je teste », « ça ne marche toujours pas »). **78 copies exactes** (même sujet, même message, même catégorie) retirées ; 23 textes identiques avec des catégories différentes conservés | Les relances identiques mènent à des équipes différentes : impossibles à classer par le texte |
| Sujets vides | 130 | Le message seul doit suffire |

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

Découpage fait **après** le retrait des 78 copies exactes (2 982 tickets), graine 42. Seuls les identifiants sont enregistrés (`outputs/splits/ids_entrainement.csv`, `ids_validation.csv`, `ids_test.csv`).

| | Effectif | Répartition des classes | Stratifié sur |
| --- | --- | --- | --- |
| Entraînement | 2 087 (70 %) | acces 28,6 %, logiciel 21,8 %, reseau 18,4 %, materiel 14,4 %, demande 10,2 %, facturation 6,7 % | `categorie` |
| Validation | 447 (15 %) | acces 28,6 %, logiciel 21,9 %, reseau 18,3 %, materiel 14,3 %, demande 10,1 %, facturation 6,7 % | `categorie` |
| Test | 448 (15 %) | acces 28,6 %, logiciel 21,9 %, reseau 18,5 %, materiel 14,5 %, demande 10,0 %, facturation 6,5 % | `categorie` |

Contrôles : aucun ticket dans deux jeux (`assert`) ; 4 tickets du test ont un texte identique à un ticket d'entraînement, mais avec une autre catégorie (relances ambiguës), donc pas de fuite. La priorité, non stratifiée, varie davantage (« basse » : 22 % en entraînement, 27 % en validation, 30 % en test).

## Ce que ce corpus ne permet pas de dire

- **Les relances sans contenu ne sont pas classables par le texte** : 23 textes identiques (sujet et message) mènent à des équipes différentes (« RE: votre demande | ça ne marche toujours pas »). Aucun modèle de texte ne peut les classer correctement ; il faudrait le fil de la conversation d'origine.
- **Quand le sujet et le message sont tous les deux peu informatifs** (« Urgent | - »), le texte ne contient pas l'équipe.
- **Juin n'a jamais été vu** : le score mesuré sur des tickets de mars à mai peut être plus optimiste que sur juin.
- **Le corpus est synthétique** : rien ne garantit que les résultats se transposent à de vrais tickets.
- **Les étiquettes du support sont prises comme vérité** : leur exactitude n'a pas été vérifiée.
- **La priorité** n'est pas répartie de la même façon dans les trois jeux : un score de priorité serait à lire avec prudence.