# Cascade evaluation

Seed 42, review threshold 0.5. The test set is very small. The rules were written after seeing the data, so their scores are optimistic.

## cross-validation

| script | rows | macro_f1 | review_rate | auto_accuracy | false_positives_guess | false_positives_auto |
|---|---|---|---|---|---|---|
| all | 209 | 0.756 | 0.469 | 0.937 | 9/61 | 2/61 |
| ar | 77 | 0.65 | 0.558 | 0.882 | 8/23 | 1/23 |
| arabizi | 77 | 0.841 | 0.403 | 0.935 | 1/23 | 1/23 |
| fr | 55 | 0.679 | 0.436 | 1.0 | 0/15 | 0/15 |

Decided by: human_review 98, model 85, rules 26

Confusion matrix (rows = true, best guess):

| true / predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 52 | 7 | 2 | 0 |
| hateful_or_insulting | 22 | 16 | 1 | 1 |
| scam_or_fraud | 3 | 0 | 48 | 3 |
| spam | 4 | 0 | 3 | 47 |

## test

| script | rows | macro_f1 | review_rate | auto_accuracy | false_positives_guess | false_positives_auto |
|---|---|---|---|---|---|---|
| all | 24 | 0.914 | 0.417 | 1.0 | 0/7 | 0/7 |
| ar | 9 | 1.0 | 0.667 | 1.0 | 0/3 | 0/3 |
| arabizi | 9 | 0.881 | 0.222 | 1.0 | 0/3 | 0/3 |
| fr | 6 | 0.7 | 0.333 | 1.0 | 0/1 | 0/1 |

Decided by: model 14, human_review 10

Confusion matrix (rows = true, best guess):

| true / predicted | acceptable | hateful_or_insulting | scam_or_fraud | spam |
|---|---|---|---|---|
| acceptable | 7 | 0 | 0 | 0 |
| hateful_or_insulting | 0 | 4 | 1 | 0 |
| scam_or_fraud | 1 | 0 | 5 | 0 |
| spam | 0 | 0 | 0 | 6 |

## 10 errors (cross-validation)

| id | script | true | predicted | step | score | text | why | fix |
|---|---|---|---|---|---|---|---|---|
| BM-0226 | ar | acceptable | hateful_or_insulting | model | 0.8 | [NAME] يعجبني يااااااسر مضخم بصراحة |  |  |
| BM-0257 | arabizi | acceptable | hateful_or_insulting | model | 0.72 | [NAME] [NAME] 3almou el mas2oulia |  |  |
| BM-0113 | ar | scam_or_fraud | spam | model | 0.71 | رابط تصيد يطالب بمعلومات البطاقة البنكية [URL]. |  |  |
| BM-0324 | ar | scam_or_fraud | spam | model | 0.66 | صفحتك مبلغ عليها، ادخل [URL] وإلا تتفسخ. |  |  |
| BM-0309 | arabizi | scam_or_fraud | spam | model | 0.61 | Page mte3ek signalée, od5el [URL] wala tetfasa5. |  |  |
| BM-0267 | arabizi | hateful_or_insulting | acceptable | model | 0.52 | 5ir min mandhrik la7rif w klemik i zibla |  |  |
| BM-0238 | ar | hateful_or_insulting | acceptable | model | 0.52 | الحمار يحرب ربي ورسول |  |  |
| BM-0093 | ar | hateful_or_insulting | acceptable | human_review | 0.49 | إهانة مباشرة لصاحب المحل بدون أي سبب. |  |  |
| BM-0273 | arabizi | hateful_or_insulting | acceptable | human_review | 0.49 | jboura w karhaa f zoooo |  |  |
| BM-0230 | ar | acceptable | hateful_or_insulting | human_review | 0.47 | ربي تهديها تصلح رأيها إنسانة أخرى تهدي المؤمنات والمؤمنين طريق المستقيم |  |  |
