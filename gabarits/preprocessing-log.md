# Journal de prétraitement : TextLab

Ce que vous faites au texte avant de le représenter, dans l'ordre, avec l'effet mesuré. En NLP, chaque nettoyage détruit de l'information : il faut donc justifier ce qu'on retire, pas seulement ce qu'on garde.

## Pipeline retenu

L'anonymisation complète est regroupée dans la fonction `anonymiser_tout` (`src/textlab.py`), appliquée **ensemble** aux deux fichiers (`tickets.csv`, mars à mai, et `tickets_a_classer.csv`, juin). Le `message` d'origine n'est jamais modifié : le résultat est la colonne `message_anon`.

| Ordre | Opération | Paramètres | Ce qu'elle retire |
| --- | --- | --- | --- |
| 1 | Masquage des adresses mail (`masquer_emails`) | Regex `[\w.-]+@[\w.-]+\.\w+` → `<EMAIL>` | Les adresses mail, y compris l'adresse générique du support |
| 2 | Masquage des téléphones (`masquer_telephones`) | Regex `\b0[67](?: \d{2}){4}\b` → `<TEL>` | Les numéros de mobile |
| 3 | Masquage des matricules (`masquer_matricules`) | Regex `EMP-\d{5}` → `<MATRICULE>` | Les matricules |
| 4 | Masquage des adresses postales (`masquer_adresses`) | Regex `MOTIF_ADRESSE` (numéro, voie, nom, virgule, code postal, ville) → `<ADRESSE>` | Les adresses postales complètes |
| 5 | Retrait du HTML (`retirer_html`) | Balises en minuscules `</?[a-z][a-z0-9]*\b[^>]*>` et `&nbsp;` → espace | Les restes de mise en forme des mails (nos étiquettes en majuscules ne sont pas touchées) |
| 6 | Masquage des noms par spaCy (`masquer_noms`) | spaCy `fr_core_news_md` 3.8.0, entités `PER`, sauf liste d'exclusion (`MOTS_PAS_NOMS`) et mot suivant « salle » → `<NOM>` | Les noms et prénoms reconnus par spaCy |
| 7 | Annuaire des noms (`construire_annuaire`, `masquer_annuaire`) | Noms repérés dans les messages bien écrits (entités spaCy, mot à majuscule après `<NOM>`, lignes « Prénom Nom »), moins les mots vus en minuscules et les exclusions ; masqués partout, quelle que soit la casse → `<NOM>` | Les noms que spaCy rate ailleurs (messages en minuscules ou en majuscules, signatures) |
| 8 | Nom de famille après `<NOM>` (`masquer_apres_nom`) | Mot écrit « Dupont » ou « DUPONT » qui suit un `<NOM>`, sauf mot vide de spaCy ou exclusion → `<NOM>` | Les noms de famille laissés quand spaCy n'a pris que le prénom |
| 9 | « Badge » des messages en majuscules (`masquer_mots_inconnus`) | Dans les messages à plus de 80 % de majuscules seulement : mot absent du vocabulaire des messages bien écrits anonymisés → `<NOM>` | Les noms uniques dans les messages en majuscules |
| 10 | Retrait des copies exactes (niveau corpus) | `drop_duplicates` sur (sujet + message anonymisé, catégorie), avant le découpage | 78 tickets identiques à un autre en tout point |
| 11 | Unité de texte | `sujet + " | " + message_anon` (colonne `texte`) | Rien : on ajoute le sujet au message |
| 12 | Tokenisation | `CountVectorizer` / `TfidfVectorizer` par défaut : minuscules, mots d'au moins 2 caractères alphanumériques | Majuscules, ponctuation, mots d'une lettre (« à », « a », « j' »). Les mots composés sont coupés (« week-end » → `week`, `end`) |
| 13 | Représentation | Candidates : sac de mots, TF-IDF, TF-IDF sans mots vides (spaCy), TF-IDF sans mots vides avec `min_df=2`. Vocabulaire appris sur l'entraînement uniquement | Selon le réglage : mots vides (dont les négations « ne », « pas »), mots vus dans un seul ticket |

Avant le pipeline, sur la cible (pas sur le texte) : normalisation de `categorie` (`normaliser_categorie` : espaces retirés, minuscules, accents retirés). 26 écritures ramenées aux 6 catégories officielles, contrôle par `assert`.

Colonne `sujet` : **non anonymisée**. C'est une liste fermée de 69 valeurs (les mêmes dans les deux fichiers, 21 caractères au maximum), toutes relues : aucune donnée personnelle, aucun filet ne sonne.

Fichiers produits : `outputs/anonymise/tickets_anon.csv` et `outputs/anonymise/tickets_a_classer_anon.csv`, **sans** la colonne `message` d'origine ni la colonne `file_attribuee` (fuite de cible). Ce dossier n'est pas versionné : c'est le code qui garantit la reproductibilité.

## Justification, opération par opération

Les traitements « qu'on fait toujours » sont ceux qui méritent le plus d'être questionnés. Passer tout en minuscules efface la distinction entre `URGENT` et `urgent`, qui porte peut-être le signal de priorité. Retirer la ponctuation efface les points d'exclamation. Retirer les mots vides efface les négations.

| Opération | Ce qu'on suppose en la faisant | Vérifié ? Comment |
| --- | --- | --- |
| Masquage des mails | Toutes les adresses contiennent un `@` et ont la forme `nom@domaine.extension` | Oui : 641 messages contiennent un `@`, les 641 sont reconnus par le motif. Deux formes observées : `prenom.nom@veloce-services.example` et `support@veloce-services.example`. Juin : 184 `@`, 184 masqués |
| Masquage de l'adresse du support | Ce n'est pas une donnée personnelle, mais tout masquer évite d'oublier une adresse personnelle | Choix assumé. Perte acceptée : on ne sait plus si le message cite le support |
| Masquage des téléphones | Tous les numéros sont des mobiles 06 ou 07 écrits par paires séparées d'espaces | Oui : un filet large (toute suite de chiffres et de séparateurs d'au moins 9 caractères) trouve exactement les mêmes 459 numéros (116 en juin) |
| Masquage des matricules | Tous les matricules ont la forme `EMP-` + 5 chiffres | Oui : un filet large (`emp` dans toute casse, séparateur facultatif, chiffres en nombre libre) trouve exactement les mêmes 308 matricules (76 en juin) |
| Masquage des adresses postales | Une adresse a la forme `numéro voie nom, code postal Ville` | Oui : un premier filet (mot de voie) faisait des fausses alertes (« en cours », « mettre en place ») ; le code postal est le vrai signe. Le motif retrouve les 119 adresses des 119 messages avec code postal (24 en juin), 0 ratée. Vérifié à l'œil : il prend toute l'adresse, sans mot en trop |
| Retrait du HTML avant spaCy | Le HTML perturbe la reconnaissance des noms | Oui : avant, « Bonne journée.</div> » et « hier.<br » étaient pris pour des personnes. Ajouter ces cas à la liste d'exclusion aurait été dangereux (un vrai nom collé à une balise n'aurait pas été masqué) |
| Masquage des noms par spaCy | Le modèle reconnaît les personnes d'après le contexte | Partiellement. Fausses alertes (formules de politesse, salles) car il a été entraîné sur de la presse. Et **oublis** découverts le 26/11 : spaCy s'appuie sur la majuscule initiale, donc il rate les noms dans les messages tout en majuscules ou tout en minuscules, des signatures « Prénom Nom » seules sur leur ligne, et parfois le nom de famille quand il ne prend que le prénom. D'où les opérations 7 à 9 |
| Liste d'exclusion `MOTS_PAS_NOMS` | Les fausses alertes fréquentes ne sont pas des personnes | Oui sur les cas observés : formules de politesse (Cdlt, Bonne, Bonjour, Cordialement, Bonne journee, jne, mrci, RE-BONJOUR), « Matricule » (signatures), « Petit » (« Petit souci » en début de message), « Thanks », « Juridique » (nom d'un dossier ou d'un service). Non vérifié sur toutes les entités |
| Règle « salle » | Un mot qui suit « salle » est un nom de salle, pas une personne | Oui : Curie, Turing et Hopper désignent des salles (projecteurs). Les conserver garde une information utile pour la catégorie |
| Annuaire des noms | Les noms du corpus reviennent souvent, donc un nom repéré dans un message bien écrit peut être cherché partout | Oui : quelques noms de famille reviennent souvent (corpus synthétique). L'annuaire n'est construit que dans les messages bien écrits (ni plus de 80 % de majuscules, ni moins de 2 %), ne garde que les mots à majuscule initiale, et retire tout mot déjà vu écrit en minuscules. Il compte 82 noms, construit **en mémoire seulement** (jamais enregistré, donc aucune liste de noms dans Git) |
| Nom de famille après `<NOM>` | Un mot à majuscule juste après un nom masqué est un nom de famille | Oui : le filet « `<NOM>` + mot à majuscule » trouvait 22 vrais noms de famille dans mars-mai et 4 en juin. Après correction, il ne reste que des fausses alertes (Petit, Matricule, Thanks, Je). Les mots vides de spaCy écartent les mots comme « Je » |
| Badge des messages en majuscules | Dans un message tout en majuscules, un mot inconnu du vocabulaire courant est probablement un nom | Oui : 99 messages concernés (24 en juin). Appliqué seulement à ces messages, car ailleurs il masquerait toutes les fautes de frappe |
| Une seule recette pour les deux fichiers, dès l'étape 1 | Le modèle doit lire juin comme il a lu mars-mai | Contrôle : la fonction `anonymiser` redonne à l'identique les 3 060 messages traités étape par étape. Pas de fuite : l'anonymisation n'utilise jamais les catégories |
| Normalisation de la cible | Les 26 écritures ne diffèrent que par les espaces, la casse et les accents | Oui : l'`assert` confirme qu'il ne reste que les 6 catégories officielles |
| Retrait des copies exactes | Une copie identique en entraînement et en test gonflerait le score | Oui : 181 copies en trop sur le message seul, 110 sur sujet + message, surtout des relances. Seules les 78 copies de même catégorie sont retirées ; la répartition des catégories ne bouge presque pas (acces 28,4 % → 28,6 %). Les 23 textes identiques à catégories différentes sont gardés : ils existeront en juin |
| Sujet + message | Le message seul ne suffit pas toujours | Oui : quand le message est vide ou dit « cf. objet », le sujet porte l'information (« VPN », « MFA ») |
| Tokenisation par défaut | Les majuscules et la ponctuation ne portent pas l'équipe | Non vérifié : supposition raisonnable pour la catégorie, mais « URGENT » et « ! » pourraient compter pour la priorité |
| Retrait des mots vides | Les mots très fréquents n'aident pas | À mesurer à l'étape 3 : 97 mots vides occupent environ 40 % des cases remplies, mais la liste de spaCy contient « ne » et « pas » (négations) |
| `min_df=2` | Un mot vu dans un seul ticket n'aide pas à généraliser | À mesurer à l'étape 3 : retire plus de la moitié du vocabulaire (1 257 → 563 mots), surtout des fautes et mots rares |

## Effet mesuré

**Effet mesuré (étape 3, validation, régression logistique identique pour toutes) :**

| Représentation | Taille du vocabulaire | F1 macro |
| --- | --- | --- |
| Sac de mots | 1 354 | 0,862 |
| **TF-IDF (retenue)** | 1 354 | **0,880** |
| TF-IDF sans mots vides | 1 257 | 0,872 |
| TF-IDF sans mots vides + `min_df=2` | 563 | 0,869 |

Baseline classe majoritaire : 0,074. Retirer les mots vides et les mots rares n'améliore pas le score ; les écarts entre représentations (moins de 2 points, environ 6 tickets) sont faibles.

Si le nettoyage complet ne fait pas mieux que le nettoyage minimal, gardez le minimal : moins de code, moins de suppositions.

## Anonymisation

Le traitement des données personnelles fait partie du pipeline, avant tout le reste.

| Type | Motif de détection | Remplacé par | Occurrences traitées (mars-mai / juin) | Restantes après contrôle |
| --- | --- | --- | --- | --- |
| Adresses mail | `[\w.-]+@[\w.-]+\.\w+` | `<EMAIL>` | 675 adresses dans 641 messages / 184 | 0 adresse, 0 `@` |
| Téléphones | `\b0[67](?: \d{2}){4}\b` | `<TEL>` | 459 / 116 | 0 avec le motif, 0 avec le filet large |
| Matricules | `EMP-\d{5}` | `<MATRICULE>` | 308 / 76 | 0 avec le motif, 0 avec le filet large |
| Adresses postales | numéro, voie, nom, virgule, code postal, ville | `<ADRESSE>` | 119 / 24 | 0 adresse, 0 code postal |
| Noms | spaCy (1 292 / 318), puis annuaire, nom de famille après `<NOM>` et badge des majuscules | `<NOM>` | **1 359 / 331** | Pas de format : contrôle par filets (lignes « Prénom Nom » : 0 ; `<NOM>` + mot à majuscule : seulement des fausses alertes) et par lecture de 44 messages ciblés (les 24 messages de juin en majuscules, 20 messages en minuscules tirés au hasard) : 0 nom restant |

Remplacer par un jeton constant plutôt que par du vide : la présence d'une adresse est parfois elle-même un signal.

**Limites connues de l'anonymisation des noms**

- Principe retenu : masquer un peu trop plutôt que laisser passer un nom. Conséquence : des fautes de frappe de politesse (bonour, bnjour, mercii, meci, cordialemen, peti...) et quelques mots rares sont masqués à tort. Perte jugée faible pour la catégorie.
- Un nom de famille qui est aussi un mot courant (vu écrit en minuscules) n'entre pas dans l'annuaire.
- Un nom unique écrit en minuscules dans un message en minuscules peut passer (1 message sur 20 avait un nom avant l'annuaire, 0 sur 20 après).
- Les vérifications des noms sont faites par échantillons, pas de façon exhaustive. Les deux échantillons de 15 messages du 23/11 n'avaient pas révélé les oublis : ils ont été trouvés en relisant des messages ciblés (majuscules, minuscules) et avec des filets.
- La liste d'exclusion est construite à la main à partir des cas observés.

## Segmentation

| | |
| --- | --- |
| Unité retenue | Le ticket entier : sujet + message anonymisé |
| Pourquoi | Le sujet porte l'information quand le message est vide ou renvoie à l'objet (« cf. objet », « voir objet ») |
| Troncature appliquée | Aucune |
| Documents perdus par la troncature | Aucun (messages de 453 caractères au maximum) |

## Reproduire ce pipeline

```
# depuis la racine du dépôt, venv activé
pip install -r requirements.txt
python -m spacy download fr_core_news_md
# ouvrir notebooks/01_cadrage.ipynb avec le kernel "AIL-NLP3 (venv)", puis Restart et Run All
# résultat : outputs/anonymise/tickets_anon.csv et outputs/anonymise/tickets_a_classer_anon.csv
# puis notebooks/02_corpus.ipynb (Restart et Run All) : copies exactes retirées, splits dans outputs/splits/
```