# Journal de prétraitement — TextLab

Ce que vous faites au texte avant de le représenter, dans l'ordre, avec l'effet mesuré. En NLP, chaque nettoyage détruit de l'information : il faut donc justifier ce qu'on retire, pas seulement ce qu'on garde.

## Pipeline retenu

| Ordre | Opération | Paramètres | Ce qu'elle retire |
| --- | --- | --- | --- |
| 1 | Masquage des adresses mail (`textlab.masquer_emails`) | Regex `[\w.-]+@[\w.-]+\.\w+`, remplacement par `<EMAIL>` | Les adresses mail, y compris l'adresse générique du support (`support@...`) |
| 2 | À faire (téléphones, matricules, noms, adresses postales) | | |

Avant le pipeline, sur la cible (pas sur le texte) : normalisation de `categorie` (`textlab.normaliser_categorie` : espaces retirés, minuscules, accents retirés). 26 écritures ramenées aux 6 catégories officielles, contrôle par `assert`.

## Justification, opération par opération

Les traitements « qu'on fait toujours » sont ceux qui méritent le plus d'être questionnés. Passer tout en minuscules efface la distinction entre `URGENT` et `urgent`, qui porte peut-être le signal de priorité. Retirer la ponctuation efface les points d'exclamation. Retirer les mots vides efface les négations.

| Opération | Ce qu'on suppose en la faisant | Vérifié ? Comment |
| --- | --- | --- |
| Masquage des mails | Toutes les adresses contiennent un `@` et ont la forme `nom@domaine.extension` | Oui : 641 messages contiennent un `@`, les 641 sont reconnus par le motif. Lecture de 20 adresses : deux formes seulement (`prenom.nom@veloce-services.example` et `support@veloce-services.example`). Reste à confirmer à la lecture d'un échantillon : aucune adresse écrite sans `@` |
| Masquage de l'adresse du support | Ce n'est pas une donnée personnelle, mais tout masquer évite d'oublier une adresse personnelle | Choix assumé. Perte acceptée : on ne sait plus si le message cite le support |
| Normalisation de la cible | Les 26 écritures ne diffèrent que par les espaces, la casse et les accents | Oui : après normalisation, l'`assert` confirme qu'il ne reste que les 6 catégories officielles |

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
| Adresses mail | `[\w.-]+@[\w.-]+\.\w+` | `<EMAIL>` | 675 adresses dans 641 messages | 0 adresse, 0 `@` restant |
| Téléphones | À faire | `<TEL>` | | |
| Matricules | À faire | `<MATRICULE>` | | |
| Noms | À faire | `<NOM>` | | |
| Adresses postales | À faire | `<ADRESSE>` | | |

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