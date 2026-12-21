# TextLab: Customer Ticket Classification

ETNA project (module AIL-NLP3): Veloce Services' support team (fictional) gets tickets by email, chat and phone, and routes each one by hand to the right team. This project predicts a ticket's category straight from its text, so routing can be automated and low-confidence cases flagged for a human. Ticket text carries personal data in the signatures, so anonymization happens first, before any cleaning or modeling touches the text.

## Data

- 3,060 labeled tickets (March to May), 2,982 after removing 78 exact duplicates; 800 unlabeled tickets to classify (June).
- 6 categories after normalizing 26 inconsistent spellings: `acces` 28.4%, `logiciel` 21.9%, `reseau` 18.4%, `materiel` 14.4%, `demande` 10.1%, `facturation` 6.8%. About a 4x gap between the largest and smallest class.
- What exploration found: personal data in roughly 41% of messages (mostly signatures, no fixed format); 20.9% contain an email address, 15.0% a phone number, 10.1% a badge number, 119 messages a full postal address; 181 near-duplicate messages beyond the 78 exact ones, mostly content-free follow-ups ("ok thanks, I'll test"); about 3% of messages in English; 5.5% with leftover HTML; 3.2% fully uppercase and 14.3% fully lowercase messages; `file_attribuee` is filled in by the support team after routing, so it leaks the target and is dropped.
- The corpus is synthetic, described as not depicting any real person, and provided with the assignment; it is already versioned under `corpus/` (see `corpus/description-corpus.md`).

Full write-up, with every number double-checked against the files: `gabarits/corpus-card.md`.

## Pipeline

1. **Anonymization** (`src/textlab.py`, function `anonymiser_tout`, applied once to both files so June is read the same way as March-May): regex for emails, phone numbers, badge numbers (`EMP-xxxxx`) and postal addresses; HTML stripped first so it doesn't confuse the next step; names via spaCy `fr_core_news_md` 3.8.0 (`PER` entities, an exclusion list for false positives like "Cordialement", a "salle" rule to keep room names such as Curie or Turing), then a directory of names found in well-written messages applied everywhere regardless of case, a rule that catches a surname following a masked name, and a rule for fully-uppercase messages (unknown word treated as a name). Occurrences replaced (March-May / June): emails 675/184, phone numbers 459/116, badge numbers 308/76, addresses 119/24, names 1,359/331. Checked with wide nets (looking for anything that looks like the pattern after masking: 0 left) and by rereading 44 targeted messages by hand.
   Known limits: verification is sample-based, not exhaustive; the rule errs toward masking too much (some misspelled politeness formulas get tagged as names); a surname that is also a common word seen in lowercase never enters the directory; a single name written in lowercase inside an all-lowercase message can still slip through.
2. **Cleaning**: the 78 exact duplicates (same subject, same anonymized message, same category) are dropped before splitting; `categorie` is normalized (26 spellings reduced to 6, checked with an assertion); the text unit is `subject + " | " + anonymized message`; default tokenization lowercases and keeps alphanumeric tokens of 2+ characters.
3. **Split**: 70/15/15, stratified on `categorie`, seed 42, done after deduplication; only the ticket ids are saved (`outputs/splits/`), never the text.
4. **Representation**, compared on validation with the same logistic regression: bag of words (F1 macro 0.862), **TF-IDF (0.880, retained)**, TF-IDF without stopwords (0.872), TF-IDF without stopwords and `min_df=2` (0.869), TF-IDF with `class_weight="balanced"` (0.874, not retained: 2 extra billing tickets caught against roughly 7 new false positives). Two pretrained alternatives were also measured: averaged spaCy vectors (0.834) and multilingual sentence-transformers (0.765).
5. **Model and final choice**: logistic regression (`max_iter=2000`, `random_state=42`) on top of TF-IDF. It has the best F1 macro among sparse representations, trains in 0.64s, predicts in 0.045ms per ticket, weighs 0.1MB, and stays explainable (the ten heaviest words per category are business terms: badge, facture, vpn, ping). The pretrained options cost more (24MB/0.26ms or 471MB/17ms per ticket) for a lower score (-4.6 and -11.5 points), so they were not worth it here.

Full justification, operation by operation: `gabarits/preprocessing-log.md`.

## Results (test set, 448 tickets, opened once)

| Class | Precision | Recall | F1 | Count |
| --- | --- | --- | --- | --- |
| acces | 0.916 | 0.938 | 0.927 | 128 |
| demande | 0.956 | 0.956 | 0.956 | 45 |
| facturation | 0.952 | 0.690 | 0.800 | 29 |
| logiciel | 0.903 | 0.949 | 0.925 | 98 |
| materiel | 0.918 | 0.862 | 0.889 | 65 |
| reseau | 0.908 | 0.952 | 0.929 | 83 |
| **Macro** | **0.925** | **0.891** | **0.904** | 448 |

Accuracy 0.917. Baseline (always predict the majority class, `acces`): accuracy 0.286, F1 macro 0.074, so the final model gains 0.830 points of F1 macro over it. Validation, used during model selection, scored close behind (F1 macro 0.880, accuracy 0.895), so the choice made on validation did not overfit to it.

Detailed error reading was done on **validation** (447 tickets, 47 errors), not on test, to keep the test set untouched until the final score. Two examples:
- `TK-128039`, "Relance | je relance, toujours bloqué" (predicted `materiel`, labeled `acces`): a content-free follow-up citing an earlier ticket the model never sees.
- `TK-511133`, "Imprimante | ...l'imprimante du 1er étage n'est plus visible sur le réseau..." (predicted `reseau`, labeled `facturation`): nothing in the text is about billing; the label looks wrong and the prediction looks right.

Billing is the stable weak spot: recall 0.690 on validation and the same 0.690 on test, the rarest class both times. About two thirds of the validation errors trace back to content-free tickets or questionable labels rather than to the model, so part of the score ceiling sits in the data.

Full breakdown, confusion matrix and all 47 commented errors: `gabarits/nlp-evaluation.md` and `gabarits/error-analysis-nlp.md`.

## Reproducibility

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download fr_core_news_md
python -m ipykernel install --user --name ail-nlp3 --display-name "AIL-NLP3 (venv)"

# Run the notebooks in order, kernel "AIL-NLP3 (venv)", Restart then Run All:
# 01_cadrage.ipynb        anonymization, regenerates outputs/anonymise/ (not versioned)
# 02_corpus.ipynb         duplicates, 70/15/15 split (seed 42), representation comparison
# 03_baseline.ipynb      baseline, 4 representations, error analysis
# 04_pre_entraines.ipynb  comparison with pretrained models, test set opened once
# 05_predictions.ipynb    outputs/predictions.csv on June's 800 tickets
```

Seed 42 everywhere (split and model). Exact package versions are frozen in `requirements.lock` (captured with `pip freeze`); `requirements.txt` lists the direct dependencies, including the exact spaCy model (`fr_core_news_md` 3.8.0).

## Limitations and what's next

- Content-free tickets (follow-ups, "?", "see subject") cannot be classified from text alone; the original ticket thread would be needed.
- Billing recall is stuck around 0.69-0.70; class weighting gains 2 tickets but adds about 7 false positives, not a good trade as is.
- One category per ticket: a message with two problems only gets one label.
- Priority was scoped out as a separate bonus task and was never modeled.
- English tickets (about 3%) are only caught by an approximate filter; their effect on the score was not isolated.
- Name anonymization is checked by sample, not exhaustively; a known gap is a single lowercase name inside an all-lowercase message.
- Next: keep a human in the loop for low-confidence predictions (16% of June's 800 tickets score below 0.5 confidence, see `outputs/predictions_confiance.csv`); have the support team review the questionable labels found in error analysis, then retrain; track the score monthly as vocabulary drifts; try fine-tuning a pretrained model instead of using one frozen.

## Structure

```
AIL-NLP3/
├── corpus/              # provided tickets (tickets.csv, tickets_a_classer.csv) and their description
├── notebooks/            # 01 anonymization, 02 corpus and splits, 03 baseline, 04 pretrained comparison, 05 predictions
├── src/                  # anonymization, cleaning, representations (textlab.py)
├── outputs/              # metrics, error examples, splits, predictions.csv (outputs/anonymise/ is not versioned)
├── gabarits/             # corpus card, preprocessing log, evaluation, error analysis, evidence pack
├── requirements.txt, requirements.lock
└── README.md
```

## Tools

Python, pandas, scikit-learn, spaCy (`fr_core_news_md`), sentence-transformers, Jupyter Notebook.

## Transparency on AI use

Built with help from Claude (Anthropic), under ETNA's AI charter, for explaining concepts, proposing methods, and writing most of the notebook and `src/textlab.py` code. Method choices (metric, anonymization approach, split, final model), execution, and verification (rereading dozens of anonymized messages and checking all 47 validation errors by hand) were done and checked by me. Full detail, including two accidental shares of unmasked text that were caught and fixed, is logged in `gabarits/evidence-pack-nlp.md` and `gabarits/note-cadrage.md`.

## Embedded & Robotics perspective

Text classification does not look embedded at first glance, but this project measured directly the trade-off that matters most for edge deployment: TF-IDF with logistic regression classifies a ticket in 0.045ms and weighs 0.1MB, against 0.26ms/24MB for averaged spaCy vectors and 17ms/471MB for a sentence-transformer, for a lower score on this task. That is the same calculus as picking a model for a microcontroller or an onboard camera: a small, explainable, CPU-only model can beat a heavier one that needs more memory and compute without even performing better. The same discipline applies either way: freeze a split before fitting anything to it, measure instead of assuming, and never send unmasked personal data off the device before it has been anonymized.
