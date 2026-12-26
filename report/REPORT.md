# ByMap IA-01: Multilingual Moderation Service — Project Report

**Author:** Mohamed  
**Project:** PFE Test IA-01 (`bymap-moderation-ia01`)  
**Seed:** `42`  
**Labels:** `acceptable`, `hateful_or_insulting`, `scam_or_fraud`, `spam`  
**Scripts covered:** Arabic-script Derja (`ar`), Arabizi (`arabizi`), French (`fr`)

---

## 1. Executive Summary

This project delivers a reproducible, lightweight content moderation service for ByMap covering Tunisian multilingual text (French, Arabic-script Derja, and Arabizi) alongside perceptual-hash-based reused-image detection.

The system uses a **three-step cascade** designed to balance automation with safety:
1. **Deterministic Rules:** High-precision heuristics flagging requests for money or verification codes combined with a phone number or link as `scam_or_fraud`.
2. **ML Classifier:** A TF-IDF (word + character n-grams) + Logistic Regression pipeline. Character n-grams are specifically chosen to handle the high spelling variance of Tunisian Arabizi while training in seconds on a small dataset.
3. **Human Review Routing:** Any prediction with model confidence below **0.5** is escalated to a human moderator.

On 5-fold cross-validation (`train + val`, 209 rows), the cascade achieves a **macro F1 of 0.756**, **93.7% accuracy on auto-decided items**, and reduces `acceptable` false positives from **9/61** (raw model best-guess) down to **2/61** (auto-decided).

---

## 2. Dataset & Validation Strategy

* **Sources:** Merged curated records from **T-HSAB**, **TUNIZI**, and synthetic moderation messages documented in `docs/annotation_guide.md`.
* **Anonymization:** Personal identifiers are replaced with placeholders (`[NAME]`, `[PHONE]`, `[URL]`).
* **Split Strategy:** Reproducible, stratified **80 / 10 / 10** split (`seed=42`) with text normalization and deduplication applied *before* splitting to prevent data leakage.
  * `cv_train_val`: 209 rows (`ar`: 77, `arabizi`: 77, `fr`: 55)
  * `val`: 23 rows (`ar`: 8, `arabizi`: 9, `fr`: 6)
  * `test`: 24 rows (`ar`: 9, `arabizi`: 9, `fr`: 6)
* **Note on Test Size:** Because the held-out test set contains only **24 rows**, each single misclassification shifts metrics noticeably. Test scores are reported as directional alongside `val` and `cv_train_val` cross-validation.

---

## 3. Text Baseline Results (No Rules / No Human Review)

Both **Logistic Regression** and **LinearSVC** were evaluated on identical TF-IDF features (`word` + `char` n-grams). Logistic Regression was selected for the service because it produces native probability scores for the human-review threshold.

### 3.1 Summary Comparison

| Model | Set | Rows | Macro F1 | Weighted F1 | Acceptable FP |
|---|---|---:|---:|---:|---:|
| **logreg** | `cv_train_val` | 209 | **0.751** | **0.767** | 9/61 (14.8%) |
| logreg | `val` | 23 | 0.696 | 0.714 | 1/6 (16.7%) |
| logreg | `test` | 24 | 0.914 | 0.916 | 0/7 (0.0%) |
| linearsvc | `cv_train_val` | 209 | 0.743 | 0.759 | 12/61 (19.7%) |
| linearsvc | `val` | 23 | 0.696 | 0.714 | 1/6 (16.7%) |
| linearsvc | `test` | 24 | 0.914 | 0.916 | 0/7 (0.0%) |

### 3.2 Per-Class Performance (`logreg`, `cv_train_val`)

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `acceptable` | 0.642 | 0.852 | 0.732 | 61 |
| `hateful_or_insulting` | 0.696 | 0.400 | 0.508 | 40 |
| `scam_or_fraud` | 0.887 | 0.870 | 0.879 | 54 |
| `spam` | 0.904 | 0.870 | 0.887 | 54 |

### 3.3 By-Script Breakdown (`logreg`, `cv_train_val`)

| Script | Rows | Macro F1 | Weighted F1 | Acceptable FP |
|---|---:|---:|---:|---:|
| `ar` | 77 | 0.636 | 0.631 | 8/23 (34.8%) |
| `arabizi` | 77 | 0.841 | 0.839 | 1/23 (4.3%) |
| `fr` | 55 | 0.679 | 0.843 | 0/15 (0.0%) |

> **Key observation:** `scam_or_fraud` and `spam` are already strongly separated across scripts. The weakest area is `hateful_or_insulting` recall (especially in French, which only has 4 rows in `cv_train_val`, and in Arabic-script Derja).

---

## 4. Full Cascade Evaluation (Rules + Model + Human Review)

With review threshold `0.5`:

### 4.1 Cross-Validation (`209` rows)
* **Decision routing:** `human_review`: 98 (46.9%), `model`: 85 (40.7%), `rules`: 26 (12.4%)

| Script | Rows | Macro F1 | Review Rate | Auto Accuracy | FP (Best Guess) | FP (Auto Only) |
|---|---:|---:|---:|---:|---:|---:|
| **all** | 209 | **0.756** | 46.9% | **0.937** | 9/61 | **2/61** |
| `ar` | 77 | 0.650 | 55.8% | 0.882 | 8/23 | 1/23 |
| `arabizi` | 77 | 0.841 | 40.3% | 0.935 | 1/23 | 1/23 |
| `fr` | 55 | 0.679 | 43.6% | 1.000 | 0/15 | 0/15 |

### 4.2 Test Set (`24` rows, directional)
* **Decision routing:** `model`: 14 (58.3%), `human_review`: 10 (41.7%)

| Script | Rows | Macro F1 | Review Rate | Auto Accuracy | FP (Best Guess) | FP (Auto Only) |
|---|---:|---:|---:|---:|---:|---:|
| **all** | 24 | **0.914** | 41.7% | **1.000** | 0/7 | **0/7** |
| `ar` | 9 | 1.000 | 66.7% | 1.000 | 0/3 | 0/3 |
| `arabizi` | 9 | 0.881 | 22.2% | 1.000 | 0/3 | 0/3 |
| `fr` | 6 | 0.700 | 33.3% | 1.000 | 0/1 | 0/1 |

---

## 5. Error Analysis

Inspecting cross-validation and validation errors revealed four clear patterns:

1. **Positive/religious slang misread as insults (`ar`, `arabizi`):**
   * `BM-0247` (`arabizi`, true `acceptable`, pred `hateful_or_insulting`): *"ya rabi orzo9ni b wald al halal"*
   * `BM-0226` (`ar`, true `acceptable`, pred `hateful_or_insulting`): *"[NAME] يعجبني يااااااسر مضخم بصراحة"*
2. **Low recall on unseen insults (`ar`, `arabizi`, `fr`):**
   * Short or dialectal insults with rare tokens default to `acceptable` (e.g., `BM-0238`, `BM-0235`, `BM-0272`, `BM-0273`).
   * French insults suffer from tiny support (`4` rows in CV), causing `BM-0020` and `BM-0021` to be confused with `scam_or_fraud` / `spam`.
3. **Scam vs. Spam boundary overlap on `[URL]` links:**
   * Phishing messages containing `[URL]` (e.g., `BM-0113`, `BM-0324`, `BM-0309`) are sometimes predicted as `spam` instead of `scam_or_fraud`.
4. **Subtle advance-fee scams without explicit link/phone triggers:**
   * `BM-0305` (*"Portable jdid b 120dt, khalles el kol 9bal ma tchoufou."*) and `BM-0285` (*"Je suis à l'étranger, payez l'acompte et je vous envoie les clés."*) were missed when no URL or phone placeholder appeared.

---

## 6. Reused-Image Detection (Perceptual Hashing)

Evaluated on **11 original reference images** and **55 modified copies** (5 transformations × 11 images). Every hash match is routed to human review.

At the selected Hamming distance threshold of **12 / 64 bits**:
* **Copies found:** **44 / 55 (80%)**
* **False matches between different images:** **2 / 55 (3.6%)** (`img02.png` / `img10.png` = 2 bits; `img01.png` / `img09.png` = 6 bits)

| Transformation | Found at Threshold 12 | Distances |
|---|---:|---|
| JPEG quality 30 | 11/11 | `[0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2]` |
| Resize 50% | 11/11 | `[0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2]` |
| Brighter 20% | 11/11 | `[0, 0, 2, 2, 2, 2, 2, 2, 4, 4, 12]` |
| Crop 3% per side | 11/11 | `[2, 2, 4, 4, 6, 6, 6, 8, 8, 8, 12]` |
| Crop 10% per side | 0/11 | `[18, 18, 18, 20, 20, 22, 22, 22, 22, 24, 26]` |

---

## 7. Known Limitations & Next Steps

* **Small dataset:** Per-script and per-class metrics have high variance, especially for French `hateful_or_insulting`.
* **Synthetic data share:** A portion of the dataset is synthetic, and heuristic rules were written after inspecting the data, so rule performance should be treated as optimistic.
* **High review rate:** 46.9% of CV texts go to human review to protect precision (reducing `acceptable` FP from 9/61 to 2/61).
* **Heavy crops & template reuse:** pHash misses 10%-per-side crops and can collide on distinct posters sharing the same background template.
* **Future work:** Expand real T-HSAB/TUNIZI/French annotations, fine-tune a multilingual/Arabic-friendly transformer encoder against the same `seed=42` splits, and add OCR extraction before text moderation.