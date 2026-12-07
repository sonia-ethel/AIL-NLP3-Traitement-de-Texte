# Analyse d'erreurs : TextLab

En NLP, l'analyse d'erreurs se fait en **lisant les documents mal classés**. Un tableau de scores ne dit pas que le modèle confond deux catégories parce que les utilisateurs emploient le même mot pour deux choses différentes.

Modèle analysé : TF-IDF + régression logistique (sans équilibrage), sur le jeu de **validation** (447 tickets, 47 erreurs). Le test reste fermé jusqu'au modèle final.

## Matrice de confusion

| Réel \ Prédit | acces | demande | facturation | logiciel | materiel | reseau |
| --- | --- | --- | --- | --- | --- | --- |
| acces | **119** | 0 | 1 | 2 | 5 | 1 |
| demande | 1 | **38** | 0 | 3 | 3 | 0 |
| facturation | 2 | 1 | **21** | 2 | 1 | 3 |
| logiciel | 3 | 0 | 1 | **92** | 2 | 0 |
| materiel | 2 | 0 | 0 | 3 | **57** | 2 |
| reseau | 3 | 0 | 0 | 4 | 2 | **73** |

## Les confusions qui comptent

| Confusion | Effectif | Conséquence pour le support | Gravité |
| --- | --- | --- | --- |
| acces → materiel | 5 | Ticket routé vers la mauvaise équipe, délai rallongé | À décider |
| reseau → logiciel | 4 | Ticket routé vers la mauvaise équipe, délai rallongé | À décider |
| facturation → reseau | 3 | Ticket routé vers la mauvaise équipe ; mais à la lecture, ces tickets parlent de réseau (étiquette douteuse) | À décider |
| Facturation : 9 tickets ratés sur 30, éparpillés dans 5 catégories | 9 | Catégorie la plus rare, rappel 0,70 | À décider |
| Urgence non détectée | À faire | Urgence non détectée | À faire (tâche priorité, bonus) |

Toutes les erreurs ne coûtent pas la même chose. Un ticket mal routé se rattrape ; une urgence manquée, moins.

## Documents commentés

Extraits issus des textes anonymisés.

### Erreur 1

| | |
| --- | --- |
| Identifiant | TK-128039 |
| Extrait | « Relance \| je relance, toujours bloqué » |
| Prédit / réel | materiel / acces |
| Hypothèse | Relance sans contenu : le ticket ne contient que quatre mots et cite un ticket précédent qu'on n'a pas. Le mot « bloqué » désigne aussi bien un compte verrouillé qu'un travail à l'arrêt. Pas décidable. |

### Erreur 2

| | |
| --- | --- |
| Identifiant | TK-316299 |
| Extrait | « \| ? » |
| Prédit / réel | logiciel / demande |
| Hypothèse | Ni sujet ni message exploitable. Le modèle ne peut que deviner. Pas décidable. |

### Erreur 3

| | |
| --- | --- |
| Identifiant | TK-511133 |
| Extrait | « Imprimante \| ... l'imprimante du 1er étage n'est plus visible sur le réseau ... » |
| Prédit / réel | reseau / facturation |
| Hypothèse | Rien dans le texte ne parle de facturation : l'étiquette semble fausse, et la prédiction semble juste. |

### Erreur 4

| | |
| --- | --- |
| Identifiant | TK-873521 |
| Extrait | « Demande \| ... Demande : un compte l'ERP pour <NOM>. par ailleurs mon compte l'ERP est encore bloqué ... » |
| Prédit / réel | acces / demande |
| Hypothèse | Deux problèmes dans un ticket (création de compte et compte bloqué). Les deux catégories sont défendables ; le modèle a suivi le mot « bloqué ». |

### Erreur 5

| | |
| --- | --- |
| Identifiant | TK-767133 |
| Extrait | « Abonnement \| l'export CSV de la messagerie apparait sur la facture de mars ... » |
| Prédit / réel | facturation / logiciel |
| Hypothèse | Les mots « abonnement » et « facture » tirent vers facturation. Le problème décrit (un service facturé après résiliation) relève aussi de la facturation : étiquette discutable. |

### Erreur 6

| | |
| --- | --- |
| Identifiant | TK-848725t |
| Extrait | « Périphérique \| Hi, my screen stays black when I boot, the LED is blinkin. » |
| Prédit / réel | materiel / logiciel |
| Hypothèse | Ticket en anglais : le vocabulaire appris est surtout français. « Périphérique » et « screen » orientent vers materiel, qui paraît d'ailleurs plausible : étiquette discutable. |

Les hypothèses utiles portent sur la langue : « le mot *bloqué* désigne un compte verrouillé et une application figée », « le ticket ne contient que trois mots », « l'utilisateur décrit la solution qu'il imagine, pas son problème », « le message est une réponse et cite le ticket précédent ».

## Performance par facteur

| Facteur | Modalité | Effectif | Score (F1 macro) | Écart au global |
| --- | --- | --- | --- | --- |
| Canal | chat | 138 | 0,916 (accuracy 0,913) | + 0,036 |
| Canal | mail | 270 | 0,850 (accuracy 0,874) | - 0,030 |
| Canal | téléphone | 39 | 0,818 (accuracy 0,974) | - 0,062 (peu fiable : 39 tickets, F1 macro instable sur les petites catégories) |
| Longueur | court (< 40 caractères) | 20 | **0,217** (accuracy 0,300) | **- 0,663** : 14 erreurs sur 20, soit 30 % des 47 erreurs |
| Longueur | moyen (40 à 200) | 368 | 0,896 (accuracy 0,918) | + 0,016 |
| Longueur | long (> 200) | 59 | 0,955 (accuracy 0,949) | + 0,075 |
| Classe | acces | 128 | 0,922 (F1) | + 0,042 |
| Classe | demande | 45 | 0,905 (F1) | + 0,025 |
| Classe | facturation | 30 | 0,792 (F1) | **- 0,088** |
| Classe | logiciel | 98 | 0,902 (F1) | + 0,022 |
| Classe | materiel | 64 | 0,851 (F1) | - 0,029 |
| Classe | reseau | 82 | 0,907 (F1) | + 0,027 |

Un écart marqué par canal est fréquent : un ticket dicté au téléphone ne ressemble pas à un mail rédigé.

## Ambiguïtés du corpus

Les cas où la vérité terrain elle-même est discutable : deux catégories également défendables, une priorité subjective. Distinguez ce que le modèle a raté de ce qui n'était pas décidable.

Lecture des 47 erreurs de validation, chaque cas vérifié un par un (estimations) :

| Cas | Pourquoi il est ambigu | Comment vous l'avez tranché |
| --- | --- | --- |
| Tickets sans information (une quinzaine) : relances, « ? », « voir objet », « c'est bon, merci », message vide | Le texte ne contient pas la catégorie ; elle est dans un ticket précédent qu'on n'a pas | Conservés dans le corpus (décision de l'étape 2) ; comptés comme non décidables |
| Étiquettes douteuses (une quinzaine) : le texte parle clairement d'une autre catégorie (ex. tickets étiquetés facturation qui parlent de réseau) | La vérité terrain semble erronée ; la prédiction paraît souvent juste | Étiquettes laissées telles quelles (le corpus d'origine n'est jamais modifié) ; documentées ici |
| Tickets à deux problèmes (environ 5) : une demande et un blocage, un problème et une facture manquante | Deux catégories également défendables | Une seule étiquette conservée (celle du corpus) |

Environ deux tiers des erreurs relèvent de ces trois cas : une partie du plafond du score est dans les données, pas dans le modèle.

## Ce que l'analyse a changé

- Après avoir vu le rappel faible de facturation (0,70), test de `class_weight="balanced"` : rappel 0,700 → 0,767, mais précision 0,913 → 0,719 et F1 macro 0,880 → 0,874. **Non retenu.**
- La lecture des erreurs n'a pas changé le modèle : la majorité des erreurs vient de tickets sans information ou d'étiquettes douteuses, qu'aucune représentation ne peut corriger.

## Biais et confidentialité

- Longueur : écart très marqué, les messages courts (< 40 caractères) sont presque toujours mal classés (accuracy 0,30 sur 20 tickets). Canal : le mail est le canal le plus faible (F1 macro 0,850) ; le téléphone a la meilleure accuracy (0,974) mais trop peu de tickets (39) pour conclure.
- Tickets en anglais : erreurs observées (ex. erreur 6), effet non mesuré. À faire.
- Confidentialité : les extraits de ce document sont issus des textes anonymisés ; `outputs/erreurs_validation.csv` ne contient que l'identifiant et les catégories, sans texte. Vérification finale des sorties du modèle : À faire.