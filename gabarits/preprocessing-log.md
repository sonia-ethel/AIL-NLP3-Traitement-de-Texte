# Journal de prétraitement — TextLab

Ce que vous faites au texte avant de le représenter, dans l'ordre, avec l'effet mesuré. En NLP, chaque nettoyage détruit de l'information : il faut donc justifier ce qu'on retire, pas seulement ce qu'on garde.

## Pipeline retenu

| Ordre | Opération | Paramètres | Ce qu'elle retire |
| --- | --- | --- | --- |
| 1 | Masquage des adresses mail (`masquer_emails`) | Regex `[\w.-]+@[\w.-]+\.\w+` → `<EMAIL>` | Les adresses mail, y compris l'adresse générique du support |
| 2 | Masquage des téléphones (`masquer_telephones`) | Regex `\b0[67](?: \d{2}){4}\b` → `<TEL>` | Les numéros de mobile |
| 3 | Masquage des matricules (`masquer_matricules`) | Regex `EMP-\d{5}` → `<MATRICULE>` | Les matricules |
| 4 | Masquage des adresses postales (`masquer_adresses`) | Regex `MOTIF_ADRESSE` (numéro, voie, nom, virgule, code postal, ville) → `<ADRESSE>` | Les adresses postales complètes |
| 5 | Retrait du HTML (`retirer_html`) | Balises en minuscules `</?[a-z][a-z0-9]*\b[^>]*>` et `&nbsp;` → espace | Les restes de mise en forme des mails (nos étiquettes en majuscules ne sont pas touchées) |
| 6 | Masquage des noms (`masquer_noms`) | spaCy `fr_core_news_md` 3.8.0, entités `PER`, sauf formules de politesse (`MOTS_PAS_NOMS`) et mot suivant « salle » → `<NOM>` | Les noms et prénoms de personnes |
| 7 | À faire (nettoyage du texte pour la représentation) | | |

Avant le pipeline, sur la cible (pas sur le texte) : normalisation de `categorie` (`normaliser_categorie` : espaces retirés, minuscules, accents retirés). 26 écritures ramenées aux 6 catégories officielles, contrôle par `assert`.

## Justification, opération par opération

Les traitements « qu'on fait toujours » sont ceux qui méritent le plus d'être questionnés. Passer tout en minuscules efface la distinction entre `URGENT` et `urgent`, qui porte peut-être le signal de priorité. Retirer la ponctuation efface les points d'exclamation. Retirer les mots vides efface les négations.

| Opération | Ce qu'on suppose en la faisant | Vérifié ? Comment |
| --- | --- | --- |
| Masquage des mails | Toutes les adresses contiennent un `@` et ont la forme `nom@domaine.extension` | Oui : 641 messages contiennent un `@`, les 641 sont reconnus par le motif. Deux formes observées : `prenom.nom@veloce-services.example` et `support@veloce-services.example`. Reste à confirmer à la lecture : aucune adresse écrite sans `@` |
| Masquage de l'adresse du support | Ce n'est pas une donnée personnelle, mais tout masquer évite d'oublier une adresse personnelle | Choix assumé. Perte acceptée : on ne sait plus si le message cite le support |
| Masquage des téléphones | Tous les numéros sont des mobiles 06 ou 07 écrits par paires séparées d'espaces | Oui : un filet large (toute suite de chiffres et de séparateurs d'au moins 9 caractères) trouve exactement les mêmes 459 numéros |
| Masquage des matricules | Tous les matricules ont la forme `EMP-` + 5 chiffres | Oui : un filet large (`emp` dans toute casse, séparateur facultatif, chiffres en nombre libre) trouve exactement les mêmes 308 matricules |
| Masquage des adresses postales | Une adresse a la forme `numéro voie nom, code postal Ville` | Oui : un premier filet (mot de voie) faisait des fausses alertes (« en cours », « mettre en place ») ; le code postal est le vrai signe. Le motif retrouve les 119 adresses des 119 messages avec code postal, 0 ratée. Vérifié à l'œil : il prend toute l'adresse, sans mot en trop |
| Retrait du HTML avant spaCy | Le HTML perturbe la reconnaissance des noms | Oui : avant, « Bonne journée.</div> » et « hier.<br » étaient pris pour des personnes. Ajouter ces cas à la liste d'exclusion aurait été dangereux (un vrai nom collé à une balise n'aurait pas été masqué) |
| Masquage des noms par spaCy | Le modèle reconnaît les personnes d'après le contexte | Partiellement : il trouve les vrais noms (aucun oubli vu dans 15 messages avec détection et 15 messages sans détection), mais fait des fausses alertes car il a été entraîné sur de la presse |
| Liste d'exclusion `MOTS_PAS_NOMS` | Les fausses alertes fréquentes sont des formules de politesse | Oui sur les 30 entités les plus fréquentes : Cdlt, Bonne, Bonjour, Cordialement, Bonne journee, jne, mrci, RE-BONJOUR. Non vérifié sur les 536 entités différentes |
| Règle « salle » | Un mot qui suit « salle » est un nom de salle, pas une personne | Oui : Curie, Turing et Hopper désignent des salles (projecteurs). Les conserver garde une information utile pour la catégorie |
| Normalisation de la cible | Les 26 écritures ne diffèrent que par les espaces, la casse et les accents | Oui : l'`assert` confirme qu'il ne reste que les 6 catégories officielles |

## Effet mesuré

| Pipeline | Score principal | Écart | Conservé ? |
| --- | --- | --- | --- |
| Texte brut | À faire | — | |
| + nettoyage minimal | À faire | | |
| + nettoyage complet | À faire | | |

Si le nettoyage complet ne fait pas mieux que le nettoyage minimal, gardez le minimal : moins de code, moins de suppositions.

## Anonymisation

Le traitement des données personnelles fait partie du pipeline, avant tout le reste.

| Type | Motif de détection | Remplacé par | Occurrences traitées | Restantes après contrôle |
| --- | --- | --- | --- | --- |
| Adresses mail | `[\w.-]+@[\w.-]+\.\w+` | `<EMAIL>` | 675 adresses dans 641 messages | 0 adresse, 0 `@` |
| Téléphones | `\b0[67](?: \d{2}){4}\b` | `<TEL>` | 459 (un par message) | 0 avec le motif, 0 avec le filet large |
| Matricules | `EMP-\d{5}` | `<MATRICULE>` | 308 | 0 avec le motif, 0 avec le filet large |
| Adresses postales | numéro, voie, nom, virgule, code postal, ville | `<ADRESSE>` | 119 | 0 adresse, 0 code postal |
| Noms | spaCy `fr_core_news_md` 3.8.0, entités `PER`, avec liste d'exclusion et règle « salle » | `<NOM>` | 1 292 (695 entités PER épargnées : formules et salles) | Pas de format : vérification par lecture de deux échantillons de 15 messages, aucun oubli vu. Limite : vérification par échantillon, pas exhaustive |

Remplacer par un jeton constant plutôt que par du vide : la présence d'une adresse est parfois elle-même un signal.

## Segmentation

| | |
| --- | --- |
| Unité retenue | À faire (ticket entier / premier message / sujet seul) |
| Pourquoi | |
| Troncature appliquée | |
| Documents perdus par la troncature | |

## Reproduire ce pipeline

```
À faire
```