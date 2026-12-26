"""Check data/dataset.csv. Run from the project root: python eval/check_dataset.py"""
import re
import sys

import pandas as pd

PATH = sys.argv[1] if len(sys.argv) > 1 else "data/dataset.csv"
COLUMNS = ["id", "text", "script", "label", "source"]
LABELS = {"acceptable", "hateful_or_insulting", "scam_or_fraud", "spam"}
SCRIPTS = {"fr", "ar", "arabizi"}

df = pd.read_csv(PATH, dtype=str).fillna("")

missing = [c for c in COLUMNS if c not in df.columns]
if missing:
    sys.exit(f"Missing columns: {missing}")

# Same text once case, punctuation, spacing and "(ref #n)" are ignored
norm = (df.text.str.lower()
        .str.replace(r"\(ref #\d+\)", "", regex=True)
        .str.replace(r"[\W_]+", " ", regex=True)
        .str.strip())

errors = {
    "empty text": df.text.str.strip() == "",
    "duplicate id": df.id.duplicated(keep=False),
    "duplicate text": norm.duplicated(keep=False),
    "unknown label": ~df.label.isin(LABELS),
    "unknown script": ~df.script.isin(SCRIPTS),
    "real link": df.text.str.contains(r"https?://|www\.", flags=re.I),
    "real phone number": df.text.str.contains(r"(?<!\d)\d{2}[ .]?\d{3}[ .]?\d{3}(?!\d)"),
    "email": df.text.str.contains(r"[\w.+-]+@[\w-]+\.\w+"),
    "mixed Latin and Arabic in a word": df.text.str.contains(r"[A-Za-z][\u0621-\u064A]|[\u0621-\u064A][A-Za-z]"),
}

failed = False
for name, mask in errors.items():
    if mask.any():
        failed = True
        print(f"\n{name}: {mask.sum()} row(s)")
        print(df.loc[mask, ["id", "text"]].head(10).to_string(index=False))

print(f"\nTotal rows: {len(df)}\n")
print(pd.crosstab(df.label, df.script, margins=True))

if len(df) < 200:
    failed = True
    print("\nFewer than 200 rows.")

print("\nFAILED" if failed else "\nOK")
sys.exit(1 if failed else 0)