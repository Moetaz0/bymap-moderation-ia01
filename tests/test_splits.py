import json
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ["train", "val", "test"]


def normalize(s):
    return (s.str.lower().str.replace(r"\(ref #\d+\)", "", regex=True)
            .str.replace(r"[\W_]+", " ", regex=True).str.strip())


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    out = tmp_path_factory.mktemp("splits")
    subprocess.run(
        [sys.executable, str(ROOT / "eval" / "make_splits.py"),
         "--input", str(ROOT / "data" / "dataset.csv"),
         "--output-dir", str(out), "--summary-path", str(out / "summary.json")],
        check=True)
    parts = {s: pd.read_csv(out / f"{s}.csv", encoding="utf-8-sig") for s in SPLITS}
    return parts, json.loads((out / "summary.json").read_text(encoding="utf-8"))


def test_no_overlap(result):
    parts, _ = result
    for a, b in combinations(SPLITS, 2):
        assert not set(normalize(parts[a].text)) & set(normalize(parts[b].text))
        assert not set(parts[a].group) & set(parts[b].group)


def test_proportions(result):
    parts, _ = result
    total = sum(len(p) for p in parts.values())
    for name, target in zip(SPLITS, (0.8, 0.1, 0.1)):
        assert abs(len(parts[name]) / total - target) <= 0.03


def test_all_labels_in_every_split(result):
    parts, _ = result
    labels = set().union(*(set(p.label) for p in parts.values()))
    assert len(labels) == 4
    for part in parts.values():
        assert set(part.label) == labels