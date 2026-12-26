import subprocess
import sys
from pathlib import Path

import joblib
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from train_baseline import LABELS, predict_one  # noqa: E402


@pytest.fixture(scope="module")
def pipeline(tmp_path_factory):
    out = tmp_path_factory.mktemp("baseline")
    subprocess.run(
        [sys.executable, str(ROOT / "eval" / "train_baseline.py"),
         "--splits-dir", str(ROOT / "data" / "splits"),
         "--report-dir", str(out), "--artifacts-dir", str(out)],
        check=True)
    return joblib.load(out / "baseline_tfidf_logreg.joblib")


@pytest.mark.parametrize("text", [
    "محلنا يفتح كل يوم",                    # ar
    "Ab3ath 20dt lel [PHONE] tawa",         # arabizi
    "Le service était très lent",           # fr
])
def test_predicts_a_valid_label(pipeline, text):
    result = predict_one(pipeline, text)
    assert result["label"] in LABELS
    assert 0 <= result["score"] <= 1


@pytest.mark.parametrize("text", ["", "   ", "\n\t", None])
def test_blank_goes_to_review(pipeline, text):
    assert predict_one(pipeline, text) == {"label": None, "score": 0.0, "needs_review": True}