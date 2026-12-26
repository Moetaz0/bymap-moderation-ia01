"""TF-IDF baseline. Run from the project root: python eval/train_baseline.py"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.preprocess import preprocess  # noqa: E402

LABELS = ["acceptable", "hateful_or_insulting", "scam_or_fraud", "spam"]
SCRIPTS = ["ar", "arabizi", "fr"]


def build(model):
    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True,
                                 token_pattern=r"(?u)\b\w+\b")),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                 sublinear_tf=True)),
    ])
    return Pipeline([("tfidf", features), ("clf", model)])


def models(seed):
    return {
        "logreg": LogisticRegression(C=5, class_weight="balanced",
                                     max_iter=2000, random_state=seed),
        "linearsvc": LinearSVC(C=1, class_weight="balanced", random_state=seed),
    }


def predict_one(pipeline, text):
    """Safe prediction: blank text gets no label and goes to human review."""
    if not isinstance(text, str) or not text.strip():
        return {"label": None, "score": 0.0, "needs_review": True}
    proba = pipeline.predict_proba([preprocess(text)])[0]
    best = proba.argmax()
    return {"label": str(pipeline.classes_[best]), "score": float(proba[best]),
            "needs_review": False}


def rate(mask, base):
    n = int(base.sum())
    return {"count": int((mask & base).sum()), "of": n,
            "rate": round(float((mask & base).sum() / n), 3) if n else None}


def scores(y, pred):
    report = classification_report(y, pred, labels=LABELS, output_dict=True,
                                   zero_division=0)
    return {
        "rows": len(y),
        "macro_f1": round(f1_score(y, pred, labels=LABELS, average="macro", zero_division=0), 3),
        "weighted_f1": round(f1_score(y, pred, labels=LABELS, average="weighted", zero_division=0), 3),
        "per_class": {k: {m: round(report[k][m], 3) for m in ("precision", "recall", "f1-score", "support")}
                      for k in LABELS},
        "confusion_matrix": confusion_matrix(y, pred, labels=LABELS).tolist(),
        # acceptable messages that were flagged as anything else
        "acceptable_false_positive_rate": rate(pred != "acceptable", y == "acceptable"),
        # for each flag: share of other-class messages wrongly given it
        "false_positive_rate": {k: rate(pred == k, y != k) for k in LABELS[1:]},
    }


def evaluate(df, pred):
    out = scores(df.label, pred)
    out["by_script"] = {s: scores(df.label[df.script == s], pred[df.script == s])
                        for s in SCRIPTS if (df.script == s).any()}
    return out


def cross_validate(df, model, seed):
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    pred = pd.Series("", index=df.index)
    for tr, te in folds.split(df, df.label + "|" + df.script, df.group):
        pipe = build(clone(model)).fit(df.text.iloc[tr], df.label.iloc[tr])
        pred.iloc[te] = pipe.predict(df.text.iloc[te])
    return pred


def md_table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(lines)


def fmt(r):
    return f"{r['count']}/{r['of']}" if r["of"] else "n/a"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--splits-dir", default="data/splits")
    p.add_argument("--report-dir", default="report")
    p.add_argument("--artifacts-dir", default="artifacts")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    data = {s: pd.read_csv(Path(args.splits_dir) / f"{s}.csv", encoding="utf-8-sig")
            for s in ("train", "val", "test")}
    for frame in data.values():
        frame["text"] = frame.text.map(preprocess)
    train = data["train"]
    # CV uses train + val only, so test stays untouched
    dev = pd.concat([train, data["val"]], ignore_index=True)

    results, fitted = {}, {}
    for name, model in models(args.seed).items():
        fitted[name] = build(model).fit(train.text, train.label)
        results[name] = {"cv_train_val": evaluate(dev, cross_validate(dev, model, args.seed))}
        for split in ("val", "test"):
            pred = pd.Series(fitted[name].predict(data[split].text), index=data[split].index)
            results[name][split] = evaluate(data[split], pred)

    best = fitted["logreg"]
    errors = []
    for split in ("val", "test"):
        for row in data[split].itertuples():
            out = predict_one(best, row.text)
            if out["label"] != row.label:
                errors.append({"split": split, "id": row.id, "script": row.script,
                               "true": row.label, "predicted": out["label"],
                               "score": round(out["score"], 2), "text": row.text})
    errors.sort(key=lambda e: -e["score"])

    note = (f"Test has only {len(data['test'])} rows, so its metrics have high variance. "
            "Read them as directional, next to val and cross-validation.")
    summary = md_table(
        ["model", "set", "rows", "macro F1", "weighted F1", "acceptable FP"],
        [[n, s, r["rows"], r["macro_f1"], r["weighted_f1"], fmt(r["acceptable_false_positive_rate"])]
         for n, sets in results.items() for s, r in sets.items()])

    md = ["# Baseline: TF-IDF (word + character) + logistic regression", f"Seed {args.seed}. {note}",
          "LinearSVC is shown for comparison. Rules and human review are not applied here.",
          "## Summary", summary]
    for split, r in results["logreg"].items():
        md += [f"## {split}: per class", md_table(
            ["class", "precision", "recall", "F1", "support"],
            [[k, v["precision"], v["recall"], v["f1-score"], int(v["support"])]
             for k, v in r["per_class"].items()])]
        md += [f"## {split}: confusion matrix (rows = true)", md_table(
            ["true \\ predicted"] + LABELS,
            [[k] + row for k, row in zip(LABELS, r["confusion_matrix"])])]
        md += [f"## {split}: by script (wrong flags / eligible rows)", md_table(
            ["script", "rows", "macro F1", "acceptable FP"] + [f"{k} FP" for k in LABELS[1:]],
            [[s, v["rows"], v["macro_f1"], fmt(v["acceptable_false_positive_rate"])]
             + [fmt(v["false_positive_rate"][k]) for k in LABELS[1:]]
             for s, v in r["by_script"].items()])]
    error_table = md_table(
        ["split", "id", "script", "true", "predicted", "score", "text"],
        [[str(v).replace("|", "/") for v in e.values()] for e in errors[:10]])
    md += [f"## Top errors (by confidence, {len(errors)} in total)", error_table]

    report, artifacts = Path(args.report_dir), Path(args.artifacts_dir)
    report.mkdir(parents=True, exist_ok=True)
    artifacts.mkdir(parents=True, exist_ok=True)
    (report / "baseline_report.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    (report / "baseline_metrics.json").write_text(json.dumps(
        {"seed": args.seed, "note": note, "models": results, "errors": errors},
        indent=2, ensure_ascii=False), encoding="utf-8")
    joblib.dump(best, artifacts / "baseline_tfidf_logreg.joblib")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Arabic on Windows
    print(note, "", summary, "", error_table, sep="\n")
    for split in ("cv_train_val", "val", "test"):
        print(f"\n{split} by script:", {s: (v["macro_f1"], fmt(v["acceptable_false_positive_rate"]))
              for s, v in results["logreg"][split]["by_script"].items()})
        print({k: v["f1-score"] for k, v in results["logreg"][split]["per_class"].items()})


if __name__ == "__main__":
    main()
