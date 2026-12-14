# Grille d'évaluation : TextLab

Comment vous mesurez, sur quoi, et pourquoi cette mesure reflète l'enjeu du support plutôt qu'une commodité de calcul.

## Métrique principale

| | |
| --- | --- |
| Métrique retenue | F1 |
| Moyennage | macro |
| Pourquoi ce choix | Les 6 catégories sont déséquilibrées (acces 28,4 %, facturation 6,8 %). Le F1 macro donne le même poids à chaque catégorie : un modèle qui abandonne facturation ou demande est puni, même s'il route bien les cas fréquents. La baseline le montre : accuracy 0,286 mais F1 macro 0,074, car elle ignore 5 catégories sur 6. Compléments : précision, rappel et F1 par catégorie, matrice de confusion. |

Le choix du moyennage n'est pas neutre : une moyenne micro se laisse porter par les classes fréquentes, une moyenne macro donne le même poids à une catégorie rare qu'à la catégorie dominante. Dites laquelle correspond au besoin : router correctement les cas fréquents, ou ne pas abandonner les cas rares.

## Protocole

| | |
| --- | --- |
| Jeu d'évaluation | Validation (447 tickets) pour tous les choix (représentation, équilibrage). Test (448 tickets) gardé fermé, évalué une seule fois avec le modèle final. |
| Schéma de validation | Découpage unique 70 / 15 / 15 (2 087 / 447 / 448), stratifié sur la catégorie, après retrait des 78 copies exactes. Identifiants dans `outputs/splits/`. |
| Graine aléatoire | 42 (découpage et modèle) |
| Ce qui reste identique entre expériences | Mêmes jeux, même unité de texte (sujet + " \| " + message anonymisé), même modèle (régression logistique, `max_iter=2000`, `random_state=42`), même métrique. Le vocabulaire et les poids IDF sont appris uniquement sur l'entraînement (`Pipeline`). Seule la représentation change. |

## Résultats par classe

**Validation, modèle retenu (TF-IDF + régression logistique, sans équilibrage) : provisoire.**

| Classe | Effectif validation | Précision | Rappel | F1 |
| --- | --- | --- | --- | --- |
| acces | 128 | 0,915 | 0,930 | 0,922 |
| demande | 45 | 0,974 | 0,844 | 0,905 |
| facturation | 30 | 0,913 | 0,700 | 0,792 |
| logiciel | 98 | 0,868 | 0,939 | 0,902 |
| materiel | 64 | 0,814 | 0,891 | 0,851 |
| reseau | 82 | 0,924 | 0,890 | 0,907 |
| **Global (macro)** | 447 | 0,902 | 0,866 | **0,880** (accuracy 0,895) |

**Test (448 tickets), modèle final TF-IDF + régression logistique, ouvert une seule fois le 14/12 :**

| Classe | Effectif test | Précision | Rappel | F1 |
| --- | --- | --- | --- | --- |
| acces | 128 | 0,916 | 0,938 | 0,927 |
| demande | 45 | 0,956 | 0,956 | 0,956 |
| facturation | 29 | 0,952 | 0,690 | 0,800 |
| logiciel | 98 | 0,903 | 0,949 | 0,925 |
| materiel | 65 | 0,918 | 0,862 | 0,889 |
| reseau | 83 | 0,908 | 0,952 | 0,929 |
| **Global (macro)** | 448 | 0,925 | 0,891 | **0,904** (accuracy 0,917) |

Le test (0,904) est cohérent avec la validation (0,880) : le choix du modèle sur la validation n'a pas surajusté. Facturation garde le même rappel sur les deux jeux (0,70 et 0,69) : c'est une limite stable, pas un accident.

## Comparaison des représentations

Le cœur du module : montrer ce que chaque représentation apporte, à modèle et protocole constants. Scores sur la validation.

| Représentation | Dimension | Score principal (F1 macro) | Temps d'entraînement | Commentaire |
| --- | --- | --- | --- | --- |
| Baseline (classe majoritaire) | sans objet | 0,074 (accuracy 0,286) | 0,02 s | Point de comparaison : prédit toujours « acces » |
| Sac de mots | 1 354 | 0,862 | Non mesuré | Le moins bon des 4 représentations creuses |
| **TF-IDF** | 1 354 | **0,880** | 0,64 s | **Retenu** : meilleur F1 macro, le plus rapide |
| TF-IDF sans mots vides (spaCy) | 1 257 | 0,872 | Non mesuré | Retirer les mots vides n'aide pas |
| TF-IDF sans mots vides + `min_df=2` | 563 | 0,869 | Non mesuré | 2,4 fois moins de mots pour une perte faible |
| TF-IDF + `class_weight="balanced"` | 1 354 | 0,874 | Non mesuré | Non retenu : 2 tickets de facturation gagnés, environ 7 fausses alertes de plus |
| Vecteurs spaCy `fr_core_news_md` (moyenne) | 300 | 0,834 | 34 s | Pré-entraîné : −4,6 points ; la moyenne dilue les mots-indices |
| sentence-transformers multilingue | 384 | 0,765 | 52 s | Pré-entraîné, sans réentraînement : −11,5 points |

Les écarts de moins de 2 points entre représentations creuses ne sont pas significatifs ; les écarts avec les modèles pré-entraînés (4,6 et 11,5 points) le sont.

## Si vous utilisez un modèle pré-entraîné

Un modèle pré-entraîné n'est pas une réponse, c'est une option à justifier. Comparez-le explicitement à une approche simple, et regardez ce qu'il coûte.

| | Approche simple (TF-IDF) | Vecteurs spaCy | sentence-transformers |
| --- | --- | --- | --- |
| Score principal (F1 macro, validation) | **0,880** | 0,834 | 0,765 |
| Temps d'inférence par ticket | 0,045 ms | 0,26 ms | 17,1 ms |
| Taille du modèle | 0,1 Mo | 24 Mo | 471 Mo |
| Explicable au métier ? | Oui : 10 mots les plus lourds par catégorie (badge, facture, vpn...), avec une limite : des mots de style pèsent aussi (nous, pour, me) | Non : 300 nombres sans sens pris un par un | Non : 384 nombres sans sens pris un par un |
| Données envoyées à un tiers ? | Non | Non : modèle installé à l'étape 1 | Non : modèle téléchargé une fois depuis Hugging Face, aucun ticket envoyé |

Sur les groupes difficiles (accuracy, validation), les pré-entraînés ne gagnent nulle part : messages de 40 caractères ou moins (20 tickets) : TF-IDF 0,30, spaCy 0,25, sentence-transformers 0,25 (baseline 0,35) ; anglais (filet, 18 tickets) : TF-IDF 0,833, sentence-transformers 0,778, spaCy 0,722. 

**Conclusion : le modèle pré-entraîné n'est pas justifié ici**, car il coûte plus pour faire moins bien. Piste non testée : réentraîner (fine-tuning) un modèle sur les tickets.

## Ce que la métrique ne dit pas

- **Facturation**, la catégorie la plus rare, a un rappel de 0,70 : 9 tickets sur 30 ratés, alors que le F1 macro global est à 0,880.
- **Une partie des erreurs vient des données, pas du modèle** (lecture des 47 erreurs de validation) : une quinzaine de tickets sans information (relances, « ? », « voir objet »), une quinzaine d'étiquettes douteuses (ex. tickets étiquetés facturation qui parlent de réseau), environ 5 tickets à deux problèmes. Le score est donc plafonné par la qualité des étiquettes.
- Les écarts de moins de 2 points entre représentations reposent sur 447 tickets : ils ne sont pas significatifs.
- **Longueur** : les messages de moins de 40 caractères (20 tickets) ont une accuracy de 0,30 et concentrent 30 % des erreurs. **Canal** : mail le plus faible (F1 macro 0,850). Tickets en anglais : effet non mesuré, À faire.
- La priorité n'est pas évaluée ici (tâche bonus séparée). À faire.