"""Leakage-free stratified 80/10/10 split.

Run from the project root: python eval/make_splits.py
"""
import argparse
import json
from itertools import combinations
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

REQUIRED = ["id", "text", "script", "label", "source"]
SPLITS = ["train", "val", "test"]


def normalize(text: pd.Series) -> pd.Series:
    """Lowercase, drop "(ref #n)" and punctuation, collapse spaces (as check_dataset.py)."""
    return (text.str.lower()
            .str.replace(r"\(ref #\d+\)", "", regex=True)
            .str.replace(r"[\W_]+", " ", regex=True)
            .str.strip())


def group_id(row) -> str:
    """Use a `group` column if filled. Otherwise BM-0280 to BM-0369 are
    translations: 15 messages per class, each written in 3 scripts."""
    if getattr(row, "group", ""):
        return row.group
    number = int(row.id.split("-")[-1])
    if 280 <= number <= 369:
        return f"tr-{row.label}-{(number - 280) % 15}"
    return row.id


def load_clean(path):
    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"Missing columns: {missing}")

    df["_norm"] = normalize(df.text)
    stats = {"input_rows": len(df)}

    empty = df._norm == ""
    stats["empty_removed"] = int(empty.sum())
    df = df[~empty]

    n_labels = df.groupby("_norm").label.transform("nunique")
    conflicts = df[n_labels > 1]
    if len(conflicts):
        print(f"WARNING: dropping {len(conflicts)} rows with conflicting labels:")
        print(conflicts[["id", "label", "text"]].to_string(index=False))
    stats["conflict_rows_removed"] = len(conflicts)
    stats["conflict_ids"] = conflicts.id.tolist()
    df = df[n_labels == 1]

    before = len(df)
    df = df.drop_duplicates("_norm").reset_index(drop=True)
    stats["duplicates_removed"] = before - len(df)
    return df, stats


def split(df, seed):
    """10 folds that keep groups together: fold 0 = test, fold 1 = val."""
    groups = df.apply(group_id, axis=1)
    strata = df.label + "|" + df.script
    folds = StratifiedGroupKFold(n_splits=10, shuffle=True, random_state=seed)
    name = pd.Series("train", index=df.index)
    for i, (_, idx) in enumerate(folds.split(df, strata, groups)):
        if i < 2:
            name.iloc[idx] = "test" if i == 0 else "val"
    return name, groups


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", default="data/dataset.csv")
    p.add_argument("--output-dir", default="data/splits")
    p.add_argument("--summary-path", default="artifacts/split_summary.json")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    out = Path(args.output_dir)
    if Path(args.input).resolve() in [(out / f"{s}.csv").resolve() for s in SPLITS]:
        raise SystemExit("The input file would be overwritten.")

    df, stats = load_clean(args.input)
    df["split"], df["group"] = split(df, args.seed)
    parts = {s: df[df.split == s] for s in SPLITS}

    overlaps = {}
    for a, b in combinations(SPLITS, 2):
        for column, what in (("_norm", "text"), ("group", "group")):
            n = len(set(parts[a][column]) & set(parts[b][column]))
            assert n == 0, f"{what} leak between {a} and {b}: {n}"
            overlaps[f"{a}-{b} {what}"] = n

    out.mkdir(parents=True, exist_ok=True)
    for s, part in parts.items():
        part.drop(columns=["_norm", "split"]).to_csv(
            out / f"{s}.csv", index=False, encoding="utf-8-sig")

    summary = {
        "seed": args.seed,
        **stats,
        "kept_rows": len(df),
        "splits": {s: {
            "rows": len(part),
            "percent": round(100 * len(part) / len(df), 1),
            "labels": part.label.value_counts().sort_index().to_dict(),
            "scripts": part.script.value_counts().sort_index().to_dict(),
        } for s, part in parts.items()},
        "overlaps": overlaps,
        "zero_overlap": not any(overlaps.values()),
    }
    path = Path(args.summary_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Seed {args.seed} | input {stats['input_rows']} | kept {len(df)} | "
          f"duplicates {stats['duplicates_removed']} | conflicts {stats['conflict_rows_removed']}")
    for column in ("label", "script"):
        table = pd.crosstab(df[column], df.split, margins=True)
        print("\n", table[SPLITS + ["All"]].to_string(), sep="")
    print("\nPercent: " + ", ".join(f"{s} {summary['splits'][s]['percent']}" for s in SPLITS))
    print("Text and group overlap between splits: 0")


if __name__ == "__main__":
    main()