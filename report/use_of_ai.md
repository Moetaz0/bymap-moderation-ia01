# Use of AI

## How AI Was Used

During the development of `bymap-moderation-ia01`, I used AI coding and writing assistants as a **supporting tool** to speed up implementation and clarify technical decisions. Specifically, AI was used to:

* **Explain concepts and trade-offs:** Explaining stratified deduplicated splitting to avoid data leakage, interpreting macro F1 vs. false-positive rates per script, and reasoning about pHash distance thresholds.
* **Draft and refine code:** Assisting in writing boilerplate and scripts (`eval/make_splits.py`, `eval/train_baseline.py`, `tests/test_splits.py`, `tests/test_baseline.py`, and FastAPI integration patterns), which I then reviewed, adapted to my repository structure, and ran locally.
* **Structure documentation:** Helping format Markdown summaries for `report/REPORT.md` and this disclosure based on my actual evaluation outputs.

## What I Did Personally

All project decisions, data handling, execution, and verification were done by me:

* Curated, anonymized, and validated the dataset (`data/dataset.csv`) using T-HSAB, TUNIZI, and synthetic messages according to `docs/annotation_guide.md`.
* Managed the Git repository, resolved branch/commit history issues, and pushed verified milestones to GitHub.
* Set up the local Python environment (`.venv`), ran all validation, splitting, training, cascade evaluation, image evaluation, and `pytest` commands on my machine.
* Inspected the model metrics and misclassified examples to document real strengths, script-level weaknesses, and system limits.

## Verification

All numbers reported in `report/REPORT.md`, `report/baseline_report.md`, `report/evaluation.md`, and `report/image_evaluation.md` come directly from running the scripts locally with `seed=42`. AI-assisted code was only kept after passing `pytest` and matching the repository's schema and conventions.