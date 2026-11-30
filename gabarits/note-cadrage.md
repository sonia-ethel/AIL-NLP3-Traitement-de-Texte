# Note de cadrage : TextLab (AIL-NLP3)

## Besoin

Le support de Véloce Services (fictif) reçoit des tickets par mail, chat et téléphone. Il veut **router automatiquement chaque ticket vers la bonne équipe** et **repérer les urgences**. Aujourd'hui, le routage est fait à la main après lecture.

## Tâche NLP retenue

- **Tâche principale** : classification de texte supervisée, multiclasse. Prédire la **catégorie** d'un ticket (équipe de destination) parmi 6 : acces, logiciel, reseau, materiel, demande, facturation.
- **Tâche secondaire (bonus, si le temps le permet)** : prédire la **priorité** (basse, normale, haute), comme une tâche **séparée** avec son propre modèle et sa propre métrique. Choix : une brique mesurée de bout en bout plutôt que deux tâches à moitié évaluées. Une tâche unique sur le couple (catégorie, priorité) donnerait 18 classes, dont certaines très rares : écartée.
- **Entrée** : le sujet et le message **anonymisé** du ticket, disponibles à l'arrivée du ticket.
- **Sortie** : une catégorie par ticket. Livrable : `outputs/predictions.csv` pour les 800 tickets de juin.

## Données

- 3 060 tickets annotés (mars à mai), 800 tickets à classer (juin, sans étiquette). Textes synthétiques traités comme réels.
- Colonne `file_attribuee` exclue : fuite (remplie par le support après le routage).
- Données personnelles anonymisées avant tout traitement (voir carte de corpus et journal de prétraitement).

## Métrique

- **Principale : F1 macro.** Les classes sont déséquilibrées (acces 28,4 % contre facturation 6,8 %, rapport d'environ 4). Le F1 macro donne le même poids à chaque catégorie : une équipe rare comme la facturation compte autant que l'accès. L'accuracy serait trompeuse : un modèle qui ignore les petites classes pourrait l'avoir correcte.
- **Compléments** : F1 par catégorie et matrice de confusion, pour savoir quelles équipes sont confondues.
- **Point de référence (baseline)** : prédire toujours la classe majoritaire (« acces »). Accuracy attendue 28,4 %, F1 macro attendu environ 0,07. À mesurer à l'étape 3.
- **Critère de succès** : battre nettement cette baseline en F1 macro, et savoir dire pour chaque catégorie ce que le modèle capture et ce qu'il rate. Seuil précis fixé après la première baseline.

## Risques identifiés

| Risque | Ce qu'on fait |
| --- | --- |
| Fuite de la cible (`file_attribuee`) | Colonne exclue et retirée des fichiers préparés |
| Données personnelles | Anonymisation mesurée avant tout traitement ; limites documentées |
| Déséquilibre des classes | F1 macro ; découpage stratifié ; regarder le score de la facturation en particulier |
| Doublons (181 messages identiques) | Enquête à l'étape 2 : un même ticket dans l'entraînement et le test gonflerait le score |
| Messages vides ou très courts (59) et sujets peu informatifs (« Re: », « Question ») | Enquête à l'étape 2 : certains tickets sont peut-être impossibles à classer |
| Texte bruité (fautes, abréviations, tout en majuscules ou en minuscules, anglais) | Mesuré dans la carte de corpus ; effet des nettoyages mesuré, pas supposé |
| Anonymisation qui masque trop (fautes de frappe, mots rares) | Perte d'information jugée faible ; à surveiller dans l'analyse d'erreurs |
| Décalage dans le temps : juin n'a jamais été vu | Limite à garder en tête : le score mesuré sur mars à mai peut être plus optimiste |

## Hors périmètre

Répondre aux tickets, router sans contrôle humain, traiter d'autres langues que le français et l'anglais présent.

## Transparence IA

Travail réalisé avec l'aide de Claude (Anthropic) pour les explications, le code proposé et la rédaction des documents, selon la Charte IA ETNA. Aucune donnée personnelle non masquée n'a été volontairement transmise à l'outil ; le détail est tenu dans un journal.