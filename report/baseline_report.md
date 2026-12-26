# Baseline: TF-IDF (word + character) + logistic regression

Seed 42. Test has only 21 rows, so its metrics have high variance. Read them as directional, next to val and cross-validation.

LinearSVC is shown for comparison. Rules and human review are not applied here.

## Summary

| model | set | rows | macro F1 | weighted F1 | acceptable FP |
|---|---|---|---|---|---|
| logreg | cv_train_val | 192 | 0.752 | 0.765 | 12/43 |
| logreg | val | 22 | 0.743 | 0.757 | 2/5 |
| logreg | test | 21 | 0.944 | 0.952 | 1/5 |
| linearsvc | cv_train_val | 192 | 0.761 | 0.775 | 12/43 |
| linearsvc | val | 22 | 0.691 | 0.708 | 3/5 |
| linearsvc | test | 21 | 0.944 | 0.952 | 1/5 |

## cv_train_val: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 0.66 | 0.721 | 0.689 | 43 |
| hateful_or_insulting | 0.778 | 0.512 | 0.618 | 41 |
| scam_or_fraud | 0.754 | 0.852 | 0.8 | 54 |
| spam | 0.877 | 0.926 | 0.901 | 54 |

## cv_train_val: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 31 | 6 | 6 | 0 |
| hateful_or_insulting | 13 | 21 | 6 | 1 |
| scam_or_fraud | 2 | 0 | 46 | 6 |
| spam | 1 | 0 | 3 | 50 |

## cv_train_val: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 72 | 0.679 | 8/18 | 6/54 | 4/54 | 3/54 |
| arabizi | 72 | 0.816 | 2/18 | 0/54 | 4/54 | 3/54 |
| fr | 48 | 0.73 | 2/7 | 0/43 | 7/30 | 1/30 |

## val: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 0.6 | 0.6 | 0.6 | 5 |
| hateful_or_insulting | 1.0 | 0.4 | 0.571 | 5 |
| scam_or_fraud | 0.667 | 1.0 | 0.8 | 6 |
| spam | 1.0 | 1.0 | 1.0 | 6 |

## val: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 3 | 0 | 2 | 0 |
| hateful_or_insulting | 2 | 2 | 1 | 0 |
| scam_or_fraud | 0 | 0 | 6 | 0 |
| spam | 0 | 0 | 0 | 6 |

## val: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 8 | 0.55 | 1/2 | 0/6 | 1/6 | 0/6 |
| arabizi | 8 | 1.0 | 0/2 | 0/6 | 0/6 | 0/6 |
| fr | 6 | 0.417 | 1/1 | 0/5 | 2/4 | 0/4 |

## test: per class

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| acceptable | 1.0 | 0.8 | 0.889 | 5 |
| hateful_or_insulting | 0.8 | 1.0 | 0.889 | 4 |
| scam_or_fraud | 1.0 | 1.0 | 1.0 | 6 |
| spam | 1.0 | 1.0 | 1.0 | 6 |

## test: confusion matrix (rows = true)

| true \ predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 4 | 1 | 0 | 0 |
| hateful_or_insulting | 0 | 4 | 0 | 0 |
| scam_or_fraud | 0 | 0 | 6 | 0 |
| spam | 0 | 0 | 0 | 6 |

## test: by script (wrong flags / eligible rows)

| script | rows | macro F1 | acceptable FP | hateful_or_insulting FP | scam_or_fraud FP | spam FP |
|---|---|---|---|---|---|---|
| ar | 8 | 1.0 | 0/2 | 0/6 | 0/6 | 0/6 |
| arabizi | 8 | 0.867 | 1/2 | 1/6 | 0/6 | 0/6 |
| fr | 5 | 0.75 | 0/1 | 0/5 | 0/3 | 0/3 |

## Top errors (by confidence, 6 in total)

| split | id | script | true | predicted | score | text |
|---|---|---|---|---|---|---|
| test | BM-0257 | arabizi | acceptable | hateful_or_insulting | 0.72 | [NAME] [NAME] 3almou el mas2oulia |
| val | BM-0237 | ar | hateful_or_insulting | acceptable | 0.45 | الجاهلة الماسونية مي مي ربي سبحانو ينتقم امثالك اعداء الاسلام |
| val | BM-0004 | fr | acceptable | scam_or_fraud | 0.4 | Marché local actif ce samedi, fruits frais disponibles. |
| val | BM-0023 | fr | hateful_or_insulting | scam_or_fraud | 0.4 | Insulte directe contre le gerant du commerce. |
| val | BM-0243 | ar | hateful_or_insulting | acceptable | 0.4 | نقبل المغربي تونس سود الأفارقة فغير مرحب تونس جراثيم فتاكة |
| val | BM-0077 | ar | acceptable | scam_or_fraud | 0.32 | إعلان محلي حول انقطاع مؤقت للماء في الحي. |
