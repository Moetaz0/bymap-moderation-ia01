# ByMap moderation service (PFE test IA-01)

Text moderation for French, Arabic-script Derja and Arabizi, plus reused-image detection.
Labels: `acceptable`, `hateful_or_insulting`, `scam_or_fraud`, `spam`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

## Reproduce the results

Run from the project root. The seed is 42.

```bash
python eval/build_dataset.py build   # downloads T-HSAB and TUNIZI
python eval/check_dataset.py     # dataset checks and counts
python eval/make_splits.py       # train/val/test
python eval/train_baseline.py    # model and baseline report
python eval/evaluate.py          # full cascade
python eval/evaluate_images.py   # image threshold
python -m pytest tests -v
```

## Run the API

```bash
python -m uvicorn app.main:app
```

Interactive documentation: http://127.0.0.1:8000/docs

```bash
curl -X POST http://127.0.0.1:8000/moderate/text -H "Content-Type: application/json" -d '{"text": "Ab3ath 20dt lel [PHONE] tawa"}'
curl -X POST http://127.0.0.1:8000/moderate/image -F "file=@data/images/originals/img01.png"
```

With Docker (after `build_dataset.py build` and `make_splits.py`):

```bash
docker build -t bymap-moderation .
docker run -p 8000:8000 bymap-moderation
```

## How it works

1. **Rules:** a request for money or a code, together with a phone number or link, is a scam.
2. **Model:** TF-IDF (word and character n-grams) with logistic regression. Character n-grams tolerate the varied spelling of Arabizi, and the model trains in seconds on a small dataset.
3. **Human review:** model confidence below 0.5.

Images are compared by perceptual hash with the reference images (threshold: 12 of 64 bits).
Every match goes to human review.

## Results

See `report/evaluation.md`, `report/image_evaluation.md` and `report/REPORT.md`.

## Main limits

- Small dataset, so scores are unstable, especially per script.
- Many messages are synthetic.
- About half of the texts go to human review.
- Heavily cropped images are missed, and posters sharing a template can match.

## Data

Synthetic rows are in `data/own.csv`. The repository also includes some T-HSAB and TUNIZI texts. No licence was found for either source; they are cited in the report, and `eval/build_dataset.py build` can rebuild them from the original repositories. See `docs/annotation_guide.md`.

