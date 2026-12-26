"""Evaluate the full cascade: rules, then model, then human review.

Run from the project root: python eval/evaluate.py
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from app.preprocess import preprocess  # noqa: E402
from app.rules import apply_rules  # noqa: E402
from train_baseline import LABELS, SCRIPTS, build, md_table, models  # noqa: E402


def cascade(train, data, seed, threshold):
    model = build(models(seed)["logreg"]).fit(train.text, train.label)
    proba = model.predict_proba(data.text)
    out = data.copy()
    out["pred"] = model.classes_[proba.argmax(axis=1)]
    out["score"] = proba.max(axis=1)
    out["step"] = ["model" if s >= threshold else "human_review" for s in out.score]
    for i, text in data.text.items():
        decision = apply_rules(text)
        if decision:
            out.loc[i, ["pred", "score", "step"]] = [decision["label"], decision["score"], "rules"]
    return out


def measure(d):
    auto = d[d.step != "human_review"]
    ok = d[d.label == "acceptable"]
    present = [c for c in LABELS if c in set(d.label)]
    return {
        "rows": len(d),
        "macro_f1": round(f1_score(d.label, d.pred, labels=present, average="macro", zero_division=0), 3),
        "review_rate": round(float((d.step == "human_review").mean()), 3),
        "auto_accuracy": round(float((auto.label == auto.pred).mean()), 3) if len(auto) else None,
        # acceptable messages wrongly flagged: best guess, then without review
        "false_positives_guess": f"{(ok.pred != 'acceptable').sum()}/{len(ok)}",
        "false_positives_auto": f"{((ok.pred != 'acceptable') & (ok.step != 'human_review')).sum()}/{len(ok)}",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--splits-dir", default="data/splits")
    p.add_argument("--report-dir", default="report")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--threshold", type=float, default=0.5)
    args = p.parse_args()

    data = {s: pd.read_csv(Path(args.splits_dir) / f"{s}.csv", encoding="utf-8-sig")
            for s in ("train", "val", "test")}
    for frame in data.values():
        frame["text"] = frame.text.map(preprocess)

    # Cross-validation on train + val (test is kept apart)
    dev = pd.concat([data["train"], data["val"]], ignore_index=True)
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=args.seed)
    cv = pd.concat([cascade(dev.iloc[a], dev.iloc[b], args.seed, args.threshold)
                    for a, b in folds.split(dev, dev.label + "|" + dev.script, dev.group)])
    test = cascade(data["train"], data["test"], args.seed, args.threshold)

    md = ["# Cascade evaluation",
          f"Seed {args.seed}, review threshold {args.threshold}. The test set is very small. "
          "The rules were written after seeing the data, so their scores are optimistic."]
    results = {}
    for name, d in (("cross-validation", cv), ("test", test)):
        sets = {"all": d, **{s: d[d.script == s] for s in SCRIPTS if (d.script == s).any()}}
        results[name] = {k: measure(v) for k, v in sets.items()}
        columns = list(results[name]["all"])
        results[name]["steps"] = d.step.value_counts().to_dict()
        matrix = confusion_matrix(d.label, d.pred, labels=LABELS)
        md += [f"## {name}",
               md_table(["script"] + columns,
                        [[k] + list(results[name][k].values()) for k in sets]),
               "Decided by: " + ", ".join(f"{k} {v}" for k, v in results[name]["steps"].items()),
               "Confusion matrix (rows = true, best guess):",
               md_table(["true / predicted"] + LABELS,
                        [[c] + list(r) for c, r in zip(LABELS, matrix)])]

    # 10 errors: wrong decisions taken without a human first, most confident first
    wrong = cv[cv.pred != cv.label].copy()
    wrong["reviewed"] = wrong.step == "human_review"
    wrong = wrong.sort_values(["reviewed", "score"], ascending=[True, False]).head(10)
    md += ["## 10 errors (cross-validation)", md_table(
        ["id", "script", "true", "predicted", "step", "score", "text", "why", "fix"],
        [[r.id, r.script, r.label, r.pred, r.step, round(r.score, 2),
          r.text.replace("|", "/"), "", ""] for r in wrong.itertuples()])]

    out = Path(args.report_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    (out / "evaluation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("\n\n".join(md))


if __name__ == "__main__":
    main()