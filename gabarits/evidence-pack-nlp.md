# Dossier de preuves : TextLab

Le rapport qui rassemble tout, pour un lecteur qui n'a pas suivi votre travail et doit décider s'il croit vos résultats.

## Le besoin, en langage métier

Le support de Véloce Services reçoit des tickets (mail, chat, téléphone) qu'il faut aujourd'hui lire pour les envoyer à la bonne équipe : accès, demandes, facturation, logiciel, matériel, réseau. Ce tri manuel prend du temps et un ticket mal routé rallonge le délai de traitement. L'objectif est de proposer automatiquement la bonne équipe, et de signaler les tickets sur lesquels le modèle hésite. Coût chiffré de la situation actuelle : À compléter si le sujet le donne.

## La tâche, en langage NLP

| | |
| --- | --- |
| Tâche | Classification de texte multi-classes (6 catégories), un ticket = une catégorie |
| Cible | `categorie` (normalisée : 26 graphies ramenées à 6 classes). La priorité, tâche secondaire, n'a pas été traitée. |
| Métrique principale et moyennage | F1, moyenne **macro** |
| Pourquoi ce choix | Les catégories sont déséquilibrées (acces 28,4 %, facturation 6,8 %). La moyenne macro donne le même poids à chaque catégorie : un modèle qui abandonne les catégories rares est puni. La baseline le montre : accuracy 0,286 mais F1 macro 0,074. |

## Ce que dit le corpus

Voir `gabarits/corpus-card.md`. Les faits qui ont réellement pesé :
- **Une colonne fuyante** : `file_attribuee` est remplie par le support après le routage. Elle donnerait la réponse au modèle : exclue dès l'étape 1.
- **Des tickets sans information** : relances (« je relance, toujours bloqué »), « ? », « voir objet ». Conservés, car ils existent en production. Les messages de 40 caractères ou moins concentrent 30 % des erreurs de validation.
- **Des étiquettes douteuses** : à la lecture des erreurs, une quinzaine de tickets de validation semblent mal étiquetés (ex. un problème d'imprimante réseau étiqueté facturation). Le score est donc en partie plafonné par la vérité terrain.
- Autres : 78 copies exactes retirées (3 060 → 2 982 tickets) ; le mail est le canal majoritaire (270 tickets sur 447 en validation) et le plus difficile (F1 macro 0,850).

## Traitement des données personnelles

- **Détecté et remplacé** par des étiquettes constantes, dans les tickets de mars à mai et de juin : adresses mail (675 et 184), téléphones (459 et 116), matricules (308 et 76), adresses postales (119 et 24), noms de personnes (1 359 et 331 `<NOM>`). Méthode : expressions régulières pour les formats fixes, retrait du HTML, spaCy `fr_core_news_md` pour les noms, annuaire des noms déjà trouvés, règle du nom de famille après `<NOM>`, traitement des messages en majuscules.
- **Vérifié** : filets larges comparés aux masques précis (0 format restant), 44 messages ciblés relus un par un, 0 nom restant trouvé. La colonne `sujet` (69 valeurs fixes) ne contient pas de donnée personnelle.
- **Stockage** : les fichiers anonymisés sont hors Git (`outputs/anonymise/`, dans `.gitignore`) ; le dépôt ne contient que des identifiants et des catégories (`outputs/splits/`, `predictions.csv`, `erreurs_validation.csv`). Les mots les plus lourds du modèle (étape 4) ne contiennent aucun nom.
- **Vérification finale du dépôt (14/12)** : `outputs/anonymise/` confirmé exclu de Git (`git check-ignore`) ; recherche de mails et de téléphones dans tous les fichiers versionnés hors `corpus/` (le corpus d'origine fourni par l'école). Deux sorties du notebook 01 affichaient des messages avant masquage (21 adresses) : sorties effacées, code conservé. Aucun téléphone trouvé. Les adresses citées dans `preprocessing-log.md` sont des modèles génériques.
- Détails et limites : `gabarits/preprocessing-log.md`.

## Ce que vous avez essayé

Scores : F1 macro sur la validation (447 tickets), même découpage, même classifieur (régression logistique).

| Représentation | Modèle | Score principal | Écart à la baseline | Retenu ? |
| --- | --- | --- | --- | --- |
| sans objet | Baseline (classe majoritaire) | 0,074 | sans objet | Référence |
| Sac de mots | Régression logistique | 0,862 | + 0,788 | Non |
| **TF-IDF** | **Régression logistique** | **0,880** | **+ 0,806** | **Oui** |
| TF-IDF sans mots vides | Régression logistique | 0,872 | + 0,798 | Non |
| TF-IDF sans mots vides + `min_df=2` | Régression logistique | 0,869 | + 0,795 | Non |
| TF-IDF | Régression logistique `class_weight="balanced"` | 0,874 | + 0,800 | Non |
| Vecteurs spaCy (pré-entraîné, moyenne) | StandardScaler + régression logistique | 0,834 | + 0,760 | Non : −4,6 points, 24 Mo |
| sentence-transformers multilingue (pré-entraîné) | StandardScaler + régression logistique | 0,765 | + 0,691 | Non : −11,5 points, 471 Mo, 17 ms par ticket |

Détails : `gabarits/embedding-comparison.csv`, `gabarits/nlp-evaluation.md`.

## Résultats

Modèle final TF-IDF + régression logistique, sur le **test** (448 tickets), ouvert une seule fois : **F1 macro 0,904**, accuracy 0,917 (validation : 0,880 et 0,895).

| Classe | Précision | Rappel | F1 | Effectif |
| --- | --- | --- | --- | --- |
| acces | 0,916 | 0,938 | 0,927 | 128 |
| demande | 0,956 | 0,956 | 0,956 | 45 |
| facturation | 0,952 | 0,690 | 0,800 | 29 |
| logiciel | 0,903 | 0,949 | 0,925 | 98 |
| materiel | 0,918 | 0,862 | 0,889 | 65 |
| reseau | 0,908 | 0,952 | 0,929 | 83 |
| **Macro** | **0,925** | **0,891** | **0,904** | 448 |

Coûts : entraînement 0,64 s, moins de 0,1 ms par ticket, 0,1 Mo.

## Où le modèle se trompe

Constats tirés de la lecture des 47 erreurs de validation (`gabarits/error-analysis-nlp.md`), extraits issus des textes anonymisés :
1. **Les tickets sans information sont ratés par tous les modèles.** « Relance | je relance, toujours bloqué » (réel : acces, prédit : materiel) ; « | ? » (réel : demande). Sur les 20 messages de 40 caractères ou moins, tous les modèles, pré-entraînés compris, ont environ 1 bonne réponse sur 3. L'information n'est pas dans le texte.
2. **Une partie des erreurs vient des étiquettes.** « Imprimante | ... l'imprimante du 1er étage n'est plus visible sur le réseau » est étiqueté facturation, et le modèle répond reseau. Environ deux tiers des erreurs relèvent de tickets sans information, d'étiquettes douteuses ou de tickets à deux problèmes.
3. **Facturation est la catégorie la plus faible, et de façon stable** : rappel 0,70 en validation, 0,69 en test. Le modèle est précis mais « timide » sur la catégorie la plus rare. L'équilibrage des classes gagne 2 tickets mais crée environ 7 fausses alertes : non retenu.

À noter aussi : les mots qui pèsent le plus sont des mots métier (badge, mfa, facture, prélèvement, vpn, ping) mais aussi des mots de style (« nous » pour facturation, « pour », « il » pour demande, « me » pour acces). Le modèle a en partie appris la façon d'écrire de chaque catégorie.

## Prédictions livrées

| | |
| --- | --- |
| Fichier | `outputs/predictions.csv` |
| Colonnes | `id`, `categorie` (la priorité n'est pas traitée) |
| Nombre de lignes | 800 (tous les tickets de juin) |

Vérifié dans `notebooks/05_predictions.ipynb` : les 800 identifiants à classer sont tous présents une seule fois, aucune valeur vide, uniquement les 6 catégories connues. Répartition prédite proche de mars-mai (acces 30,6 %, logiciel 21,5 %, reseau 17,2 %, materiel 15,2 %, demande 10,1 %, facturation 5,2 %). 131 tickets (16 %) ont une confiance inférieure à 0,5 : liste dans `outputs/predictions_confiance.csv`.

## Reproduire l'ensemble

```
git clone <dépôt>
cd AIL-NLP3
python3 -m venv venv
source venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m ipykernel install --user --name ail-nlp3 --display-name "AIL-NLP3 (venv)"

# Exécuter les notebooks dans l'ordre, kernel "AIL-NLP3 (venv)", Restart puis Run All :
# 01_cadrage.ipynb       anonymisation, régénère outputs/anonymise/ (hors Git)
# 02_corpus.ipynb        doublons, découpage 70/15/15 (graine 42), représentations
# 03_baseline.ipynb      baseline, 4 représentations, analyse d'erreurs
# 04_pre_entraines.ipynb comparaison avec les modèles pré-entraînés, test (une fois)
# 05_predictions.ipynb   predictions.csv sur les tickets de juin
```

Graine 42 partout ; identifiants des trois jeux dans `outputs/splits/` ; versions figées dans `requirements.txt` et `requirements.lock`. Le modèle sentence-transformers (environ 470 Mo) est téléchargé au premier lancement.

## Limites et conditions d'usage

**Ce que le modèle ne sait pas faire :**
- Classer les tickets sans contenu (relances, « ? ») : il faut le ticket d'origine.
- Trouver tous les tickets de facturation (69 % de rappel).
- Gérer deux problèmes dans un même ticket (une seule catégorie prédite).
- Repérer les urgences : la priorité n'est pas traitée.
- Garantir son comportement sur des tickets écrits autrement : il s'appuie en partie sur des habitudes d'écriture d'un corpus synthétique.
- Les tickets en anglais n'ont été repérés que par un filet approximatif (18 en validation).

**Avant de router de vrais tickets :**
- Garder un humain dans la boucle : le modèle **propose** une équipe, et les tickets à confiance faible (16 % en juin) sont vérifiés à la main.
- Faire revoir les étiquettes douteuses par le support, puis réentraîner.
- Suivre le score chaque mois sur un échantillon relu, car le vocabulaire des tickets évolue (nouvelles applications, nouveaux équipements).
- Piste non testée : réentraîner (fine-tuning) un modèle pré-entraîné sur les tickets.

## Transparence sur l'usage de l'IA

- **Outil** : Claude (Anthropic), en assistant de travail à toutes les étapes.
- **Ce que Claude a fait** : explications des notions (tokenisation, sac de mots, TF-IDF, embeddings), proposition de méthodes (anonymisation par filet et masque, découpage, protocole de comparaison), écriture de la majorité du code des notebooks et de `src/textlab.py`, rédaction de premières versions des gabarits à partir des chiffres mesurés.
- **Ce que j'ai fait et vérifié moi-même** : exécution de tout le code sur ma machine ; lecture des données et des sorties ; constats (fuite `file_attribuee`, catégories hétérogènes, doublons, noms ratés par l'anonymisation, catégorie la plus faible) ; relecture de 44 messages anonymisés et des 47 erreurs de validation ; vérification une par une des familles d'erreurs ; choix de la métrique, de la représentation et du modèle final ; relecture des livrables.
- **Texte du corpus envoyé à un service tiers** : oui, à Claude. Des sorties de code et des extraits de tickets **anonymisés** (dont les 47 erreurs de validation) ont été partagés pour l'analyse. Par erreur, quelques extraits non masqués ont été partagés deux fois (le 23/11, de petits extraits ; le 26/11, deux noms de famille). Je les ai ensuite masqués moi-même avant tout envoi. Aucun ticket n'a été envoyé aux modèles pré-entraînés : ils tournent en local.

Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).