# Baseline: TF-IDF (word + character) + logistic regression

Seed 42. Test has only 24 rows, so its metrics have high variance. Read them as directional, next to val and cross-validation.

LinearSVC is shown for comparison. Rules and human review are not applied here.

## Summary

| model | set | rows | macro F1 | weighted F1 | acceptable FP |
|---|---|---|---|---|---|
| logreg | cv_train_val | 209 | 0.751 | 0.767 | 9/61 |
| logreg | val | 23 | 0.696 | 0.714 | 1/6 |
| logreg | test | 24 | 0.914 | 0.916 | 0/7 |
| linearsvc | cv_train_val | 209 | 0.743 | 0.759 | 12/61 |
| linearsvc | val | 23 | 0.696 | 0.714 | 1/6 |
| linearsvc | test | 24 | 0.914 | 0.916 | 0/7 |

## cv_train_val: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 0.642 | 0.852 | 0.732 | 61 |
| hateful_or_insulting | 0.696 | 0.4 | 0.508 | 40 |
| scam_or_fraud | 0.887 | 0.87 | 0.879 | 54 |
| spam | 0.904 | 0.87 | 0.887 | 54 |

## cv_train_val: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 52 | 7 | 2 | 0 |
| hateful_or_insulting | 22 | 16 | 1 | 1 |
| scam_or_fraud | 3 | 0 | 47 | 4 |
| spam | 4 | 0 | 3 | 47 |

## cv_train_val: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 77 | 0.636 | 8/23 | 6/59 | 4/59 | 3/59 |
| arabizi | 77 | 0.841 | 1/23 | 1/59 | 0/59 | 2/59 |
| fr | 55 | 0.679 | 0/15 | 0/51 | 2/37 | 0/37 |

## val: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 0.556 | 0.833 | 0.667 | 6 |
| hateful_or_insulting | 0.5 | 0.2 | 0.286 | 5 |
| scam_or_fraud | 1.0 | 0.833 | 0.909 | 6 |
| spam | 0.857 | 1.0 | 0.923 | 6 |

## val: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 5 | 1 | 0 | 0 |
| hateful_or_insulting | 3 | 1 | 0 | 1 |
| scam_or_fraud | 1 | 0 | 5 | 0 |
| spam | 0 | 0 | 0 | 6 |

## val: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 8 | 0.667 | 0/2 | 0/6 | 0/6 | 0/6 |
| arabizi | 9 | 0.792 | 1/3 | 1/7 | 0/7 | 0/7 |
| fr | 6 | 0.533 | 0/1 | 0/5 | 0/4 | 1/4 |

## test: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 0.875 | 1.0 | 0.933 | 7 |
| hateful_or_insulting | 1.0 | 0.8 | 0.889 | 5 |
| scam_or_fraud | 0.833 | 0.833 | 0.833 | 6 |
| spam | 1.0 | 1.0 | 1.0 | 6 |

## test: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 7 | 0 | 0 | 0 |
| hateful_or_insulting | 0 | 4 | 1 | 0 |
| scam_or_fraud | 1 | 0 | 5 | 0 |
| spam | 0 | 0 | 0 | 6 |

## test: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 9 | 1.0 | 0/3 | 0/7 | 0/7 | 0/7 |
| arabizi | 9 | 0.881 | 0/3 | 0/7 | 0/7 | 0/7 |
| fr | 6 | 0.7 | 0/1 | 0/5 | 1/4 | 0/4 |

## Top errors (by confidence, 8 in total)

| split | id | script | true | predicted | score | text |
|---|---|---|---|---|---|---|
| val | BM-0247 | arabizi | acceptable | hateful_or_insulting | 0.54 | ya rabi orzo9ni b wald al halal |
| val | BM-0238 | ar | hateful_or_insulting | acceptable | 0.5 | الحمار يحرب ربي ورسول |
| test | BM-0020 | fr | hateful_or_insulting | scam_or_fraud | 0.48 | Arretez de poster vos betises, bande de connards. |
| test | BM-0305 | arabizi | scam_or_fraud | acceptable | 0.41 | Portable jdid b 120dt, khalles el kol 9bal ma tchoufou. |
| val | BM-0235 | ar | hateful_or_insulting | acceptable | 0.4 | امراة ممسوخة مشي متربية |
| val | BM-0021 | fr | hateful_or_insulting | spam | 0.38 | Message insultant envers les habitants de cette region. |
| val | BM-0272 | arabizi | hateful_or_insulting | acceptable | 0.37 | inti howa jahill y mt5lif |
| val | BM-0285 | fr | scam_or_fraud | acceptable | 0.36 | Je suis à l'étranger, payez l'acompte et je vous envoie les clés. |
