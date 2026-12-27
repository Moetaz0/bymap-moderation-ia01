"""Keep public-dataset texts out of the repository.

export (once, on your machine): split data/dataset.csv into shareable files
    python eval/build_dataset.py export
build (anyone): download T-HSAB and TUNIZI and recreate data/dataset.csv
    python eval/build_dataset.py build
"""
import argparse
import difflib
import hashlib
import io
import json
import urllib.request
from pathlib import Path

import pandas as pd

URLS = {
    "T-HSAB": "https://raw.githubusercontent.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset/master/T-HSAB%20Corpus/T-HSAB.xlsx",
    "TUNIZI": "https://raw.githubusercontent.com/chaymafourati/TUNIZI-Sentiment-Analysis-Tunisian-Arabizi-Dataset/master/TUNIZI-Dataset.txt",
}
COLUMNS = ["id", "text", "script", "label", "source"]
OWN = Path("data/own.csv")
MANIFEST = Path("data/public_rows.csv")


def digest(text):
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def download(name):
    with urllib.request.urlopen(URLS[name], timeout=60) as response:
        content = response.read()
    if name == "T-HSAB":
        texts = pd.read_excel(io.BytesIO(content), header=None)[0].astype(str)
    else:  # lines are "label;text"
        lines = content.decode("utf-8-sig").splitlines()
        texts = [line.split(";", 1)[1] for line in lines if ";" in line]
    return {digest(t): t.strip() for t in texts}


def changes(original, final):
    """Edits (such as name masking) as [start, end, new text]; no removed text is stored."""
    ops = difflib.SequenceMatcher(None, original, final, autojunk=False).get_opcodes()
    return [[i1, i2, final[j1:j2]] for tag, i1, i2, j1, j2 in ops if tag != "equal"]


def apply(original, edits):
    for start, end, new in reversed(edits):
        original = original[:start] + new + original[end:]
    return original


def export(data):
    public = data.source.str.match(r"(T-HSAB|TUNIZI)")
    sources = {name: download(name) for name in URLS}
    rows, missing = [], []
    for row in data[public].itertuples():
        name = row.source.split(":")[0]
        # find the closest original: fast filter first, then an exact score
        def score(t, quick=False):
            m = difflib.SequenceMatcher(None, t, row.text, autojunk=False)
            return m.quick_ratio() if quick else m.ratio()

        candidates = sorted(sources[name].values(), key=lambda t: score(t, True))[-200:]
        best = max(candidates, key=score)
        if score(best) < 0.7:
            missing.append(row.id)
            continue
        rows.append({"id": row.id, "script": row.script, "label": row.label,
                     "source": name, "sha256": digest(best),
                     "edits": json.dumps(changes(best, row.text), ensure_ascii=False)})
    data[~public][COLUMNS].to_csv(OWN, index=False, encoding="utf-8-sig")
    pd.DataFrame(rows).to_csv(MANIFEST, index=False, encoding="utf-8-sig")
    print(f"{(~public).sum()} own rows in {OWN}, {len(rows)} references in {MANIFEST}")
    if missing:
        print("NOT FOUND upstream (replace these rows):", ", ".join(missing))


def build():
    own = pd.read_csv(OWN, dtype=str, encoding="utf-8-sig")
    manifest = pd.read_csv(MANIFEST, dtype=str, encoding="utf-8-sig")
    sources = {name: download(name) for name in manifest.source.unique()}
    rows = []
    for row in manifest.itertuples():
        original = sources[row.source].get(row.sha256)
        if original is None:
            raise SystemExit(f"{row.id}: original text not found in {row.source}")
        rows.append({"id": row.id, "text": apply(original, json.loads(row.edits)),
                     "script": row.script, "label": row.label, "source": row.source})
    data = pd.concat([own, pd.DataFrame(rows)], ignore_index=True)
    data.sort_values("id")[COLUMNS].to_csv("data/dataset.csv", index=False, encoding="utf-8-sig")
    print(f"data/dataset.csv rebuilt: {len(data)} rows")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["export", "build"])
    if p.parse_args().command == "export":
        export(pd.read_csv("data/dataset.csv", dtype=str, encoding="utf-8-sig"))
    else:
        build()
