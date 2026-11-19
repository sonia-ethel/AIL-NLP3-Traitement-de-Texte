# TextLab — description du corpus

## Le cas

Le support de Véloce Services (fictif) reçoit chaque jour des tickets par mail, par chat et par téléphone (retranscrits). Ils sont lus un par un puis routés vers la bonne équipe. L'entreprise veut automatiser ce routage : prédire la **catégorie** d'un ticket à partir de son texte et, si possible, sa **priorité**, pour que les urgences ne dorment pas dans la file.

Vous recevez un extrait de cet export, tel qu'il sort de l'outil de tickets. Les textes sont synthétiques et ne décrivent aucune personne réelle. Ils ressemblent pourtant à de vrais tickets, avec ce que ça implique : fautes, formulations approximatives, informations personnelles laissées dans les signatures.

| Fichier | Contenu | Étiquettes |
| --- | --- | --- |
| `tickets.csv` | Tickets reçus de mars à mai. | `categorie` et `priorite` présentes |
| `tickets_a_classer.csv` | Tickets reçus en juin, **tels qu'ils arrivent au support**. | absentes |

Le second fichier sert à produire des prédictions que vous joindrez à votre dossier de preuves. Ses colonnes sont celles connues à réception du ticket.

## Les colonnes

| Colonne | Description |
| --- | --- |
| `id` | Identifiant du ticket. |
| `date` | Date et heure de réception. |
| `canal` | `mail`, `chat` ou `telephone`. |
| `sujet` | Objet saisi par le demandeur, parfois vide ou générique. |
| `message` | Texte du ticket, tel que reçu. |
| `file_attribuee` | File de traitement dans laquelle le ticket a été rangé par le support. |
| `categorie` | **Cible principale.** `acces`, `logiciel`, `reseau`, `materiel`, `demande`, `facturation`. |
| `priorite` | **Cible secondaire.** `basse`, `normale`, `haute`. |

## Les catégories

| Catégorie | Ce qu'elle recouvre |
| --- | --- |
| `acces` | Comptes, mots de passe, droits, double authentification. |
| `logiciel` | Anomalie d'une application : plantage, erreur, mise à jour, synchronisation. |
| `reseau` | VPN, wifi, lenteur, serveur injoignable. |
| `materiel` | Poste, écran, imprimante, périphériques, téléphonie. |
| `demande` | Besoin nouveau : licence, matériel, compte à créer, départ ou arrivée. |
| `facturation` | Factures, prélèvements, abonnements, notes de frais. |

## Ce que vous devez établir vous-même

Cette description dit ce que le corpus est censé contenir. Avant tout nettoyage, votre carte de corpus doit répondre au moins à ces questions :

- Combien de tickets par catégorie, et qu'en déduisez-vous sur la métrique à retenir ?
- Quelles **données personnelles** se trouvent dans les messages, et que devez-vous en faire avant tout traitement, en particulier avant d'appeler un modèle hébergé ? Lisez cinquante messages au hasard.
- Les catégories sont-elles écrites de façon homogène ?
- Quels messages sont vides, dupliqués, en anglais, en style SMS, en majuscules, ou encombrés de restes de HTML et de fils de discussion cités ?
- Quelles colonnes sont connues **à la réception du ticket** et lesquelles ne le sont qu'après traitement ? Comparez les deux fichiers.
- Un ticket peut-il relever de deux catégories ? Que fait votre étiquetage dans ce cas ?
- Le vocabulaire de l'urgence suffit-il à prédire la priorité ?

## Format des prédictions à joindre

Un fichier `predictions.csv` avec les colonnes `id`, `categorie` et, si vous traitez la priorité, `priorite`, une ligne par ticket de `tickets_a_classer.csv`, avec les valeurs écrites exactement comme ci-dessus.
