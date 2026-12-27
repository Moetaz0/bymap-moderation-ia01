# ByMap IA-01: multilingual moderation service

## 1. Goal

ByMap posts mix French, Arabic, Derja (Arabic script or Arabizi) and English. This service classifies a short text as `acceptable`, `hateful_or_insulting`, `scam_or_fraud` or `spam`, and sends uncertain cases to a human. Two mistakes matter most: letting a scam through, and blocking a legitimate Derja message.

## 2. Data

### Sources

| Source | Rows | Content |
|---|---|---|
| Initial synthetic set (`synthetic_bymap`) | 60 | All four classes |
| Synthetic, AI-written (`synthetic`) | 110 | Scam, spam and normal messages |
| TUNIZI | 33 | Arabizi and some French comments, relabelled |
| T-HSAB | 30 | Arabic-script comments |

TUNIZI is a Tunisian Arabizi sentiment dataset (Fourati, Messaoudi and Haddad, 2020), so its positive/negative labels were replaced with the four classes. T-HSAB (Mulki et al., 2019) labels comments as normal, abusive or hate; the last two became `hateful_or_insulting`.

**Licences.** Neither official repository showed a licence file or licence terms in its README when checked (27 December 2026), so their texts are not redistributed. The repository holds `data/own.csv` (synthetic rows) and `data/public_rows.csv` (labels, text hashes and masking positions). `eval/build_dataset.py build` downloads the sources and recreates `data/dataset.csv`.

### Composition

| Class | ar | arabizi | fr | Total |
|---|---|---|---|---|
| acceptable | 26 | 26 | 16 | 68 |
| hateful_or_insulting | 20 | 20 | 5 | 45 |
| scam_or_fraud | 20 | 20 | 20 | 60 |
| spam | 20 | 20 | 20 | 60 |
| Total | 86 | 86 | 61 | 233 |

### Preparation

The first version had 216 rows but only 60 different messages, repeated with a reference number. The copies were removed, because they would have appeared in both training and test.

Phone numbers and links are written `[PHONE]` and `[URL]`, and detected names `[NAME]`. The API applies the same replacement to phone numbers and links, but does not detect names. `eval/check_dataset.py` checks duplicates, labels, leftover numbers and links, and mixed alphabets. It cannot check whether a label is correct.

The labelling rules are in `docs/annotation_guide.md`. No inter-annotator agreement was measured.

### Splits

The split is about 80/10/10 (186 train, 23 validation, 24 test), with seed 42. Translations of the same synthetic message stay in the same split. Because validation and test are small, the main results use 5-fold cross-validation on the 209 train and validation rows.

## 3. Decision cascade

1. **Rules.** A request for money or a code, together with a phone number or link, is classed as a scam. Requiring both avoids flagging a shop that only gives its number.
2. **Model.** TF-IDF on word and character n-grams, with logistic regression. Character n-grams tolerate the varied spelling of Arabizi, training takes seconds, and the model gives a probability per class. LinearSVC scored similarly (macro F1 0.757 against 0.745) and gives no probabilities directly.
3. **Human review.** Below a confidence of 0.5 the message is flagged `needs_review`. This favours caution over automation; the value was not optimised.

No LLM is used. The API is `POST /moderate/text`, returning the label, score, deciding step, reason and review flag.

## 4. Results

### Cross-validation, full cascade

| | All | ar | arabizi | fr |
|---|---|---|---|---|
| Rows | 209 | 77 | 77 | 55 |
| Macro F1 (best guess) | 0.749 | 0.613 | 0.848 | 0.678 |
| Sent to review | 50% | 58% | 44% | 47% |
| Accuracy without review | 93% | 88% | 93% | 100% |
| Normal flagged (best guess) | 14/61 | 9/23 | 4/23 | 1/15 |
| Normal flagged without review | 3/61 | 1/23 | 2/23 | 0/15 |

Rules decided 26 messages, the model 78, and 105 went to review.

### Confusion matrix (cross-validation, rows are true labels)

| true / predicted | acceptable | hateful | scam | spam |
|---|---|---|---|---|
| acceptable | 47 | 11 | 3 | 0 |
| hateful | 21 | 18 | 1 | 0 |
| scam | 2 | 0 | 49 | 3 |
| spam | 5 | 0 | 3 | 46 |

### Test set

On 24 rows, macro F1 is 0.914 (ar 1.0, arabizi 0.881, fr 0.700), with no normal message flagged and 46% sent to review. No rule fired. This set is too small to support conclusions.

## 5. Ten errors

The explanations are hypotheses, not tested causes.

| ID | True → predicted (score) | Likely cause | Possible fix |
|---|---|---|---|
| BM-0226 | acceptable → hateful (0.73) | Informal Derja praise resembles the style of the T-HSAB comments | More friendly, informal Arabic messages |
| BM-0113 | scam → spam (0.71) | The row describes a phishing link instead of being one | Rewrite it as a real message |
| BM-0324 | scam → spam (0.66) | Account threat with a link; spam examples also carry links | Add a rule or examples for account threats |
| BM-0309 | scam → spam (0.62) | Same message in Arabizi | Same fix |
| BM-0238 | hateful → acceptable (0.52) | Religious insult with little similar training data | Add varied examples |
| BM-0256 | acceptable → hateful (0.51) | Short condolence with few familiar words | Add condolences and blessings |
| BM-0254 | acceptable → hateful (0.50) | Praise written with spellings rare in training | More positive Arabizi messages |
| BM-0093 | hateful → acceptable (0.49, review) | Describes an insult without containing one | Rewrite the row |
| BM-0253 | acceptable → hateful (0.49, review) | Elongated words are unseen features | Shorten repeated letters before training |
| BM-0237 | hateful → acceptable (0.48, review) | Religious wording also common in normal messages | Add varied hostile and neutral religious messages |

Human review caught the last three. The first seven would have been decided automatically.

## 6. Reused images

Option (b) was chosen. Each image gets a 64-bit perceptual hash, compared with the reference images. A match is a difference of 12 bits or fewer, and always goes to human review.

The test used 11 originals (10 generated posters and 1 photo), each changed in 5 ways.

| Change | Copies found |
|---|---|
| JPEG quality 30 | 11/11 |
| Resize 50% | 11/11 |
| Brightness +20% | 11/11 |
| Crop 3% per side | 11/11 |
| Crop 10% per side | 0/11 |

Overall, 44 of 55 copies were found and 2 of 55 pairs of different images matched. Both false matches were posters built on the same template with different text (distances 2 and 6). The closest unrelated pair differed by 18. A threshold of 16 finds one more copy with no new false match, but leaves only a small margin. The threshold was chosen and measured on the same images, so these figures are optimistic.

## 7. Limits and next steps

- **Weak insult detection.** Cross-validation classed 21 of 40 hateful messages as acceptable.
- **Heavy review load.** Almost half of the messages need a person.
- **Small data.** Scores per script rest on few rows, especially for French insults. English is barely covered.
- **Source bias.** Scam and spam are entirely synthetic, so their scores are probably higher than in real use.
- **Rules.** They were written after seeing the data, miss other spellings, and would flag an honest request to send a CV to a link.
- **Images.** Heavy crops are missed, and text inside new images is not read.

Next: collect real anonymised examples with a second annotator, try multilingual embeddings or an Arabic model, choose the review threshold from the cost of each error, and add OCR.

## 8. Use of AI

Claude was used for planning, code, synthetic data, row selection and drafting this report. Details are in `report/use_of_ai.md`.
