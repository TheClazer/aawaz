"""Evaluate AAWAZ's detector on the public BothBosu/scam-dialogue test split (Apache-2.0).

The dataset is English, synthetic, US-style phone dialogues (SSN, tech support, refunds, ...).
AAWAZ's lexicon targets scripts common in India, so this is an out-of-domain check.

Usage (from backend/):
    python tools/eval_public.py              # downloads the test split to a temp folder
    python tools/eval_public.py path/to/scam-dialogue_test.csv
"""
import csv
import os
import sys
import tempfile
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("AAWAZ_DB", os.path.join(tempfile.mkdtemp(), "eval.db"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import analyze_text  # noqa: E402

URL = "https://huggingface.co/datasets/BothBosu/scam-dialogue/resolve/main/scam-dialogue_test.csv"


def load(path: str | None) -> list[dict]:
    if not path:
        path = os.path.join(tempfile.gettempdir(), "scam-dialogue_test.csv")
        if not os.path.exists(path):
            urllib.request.urlretrieve(URL, path)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def metrics(rows: list[tuple[bool, bool]]) -> dict:
    tp = sum(1 for y, p in rows if y and p)
    fp = sum(1 for y, p in rows if not y and p)
    fn = sum(1 for y, p in rows if y and not p)
    tn = sum(1 for y, p in rows if not y and not p)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    acc = (tp + tn) / len(rows) if rows else 0.0
    return {"n": len(rows), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": prec, "recall": rec, "f1": f1, "fpr": fpr, "accuracy": acc}


def main():
    data = load(sys.argv[1] if len(sys.argv) > 1 else None)
    pairs, by_type, by_risk = [], defaultdict(list), Counter()
    step_hits = Counter()
    missed = []
    for row in data:
        y = row["label"].strip() == "1"
        r = analyze_text(row["dialogue"], "en")
        p = r["risk"] in ("high", "caution")
        pairs.append((y, p))
        by_type[row["type"]].append((y, p))
        by_risk[(y, r["risk"])] += 1
        for h in r["heard"]:
            step_hits[(y, h["step"])] += 1
        if y and not p:
            missed.append((row["type"], row["dialogue"][:220].replace("\n", " ")))

    m = metrics(pairs)
    print(f"Overall (n={m['n']}): precision {m['precision']:.2f}  recall {m['recall']:.2f}  "
          f"F1 {m['f1']:.2f}  false-positive rate {m['fpr']:.2f}  accuracy {m['accuracy']:.2f}")
    print(f"  TP {m['tp']}  FP {m['fp']}  FN {m['fn']}  TN {m['tn']}")
    print("\nPer type: scams caught / scams, legit flagged / legit")
    for t, rows in sorted(by_type.items()):
        mm = metrics(rows)
        scams = mm["tp"] + mm["fn"]
        legit = mm["fp"] + mm["tn"]
        print(f"  {t:14s} recall {mm['tp']}/{scams}  false positives {mm['fp']}/{legit}")
    print("\nRisk levels:", dict(by_risk))
    print("\nSteps detected (scam / legit):")
    for s in sorted({k[1] for k in step_hits}):
        print(f"  {s:14s} {step_hits[(True, s)]:4d} / {step_hits[(False, s)]:4d}")
    print("\nSample missed scams:")
    for t, d in missed[:15]:
        print(f"  [{t}] {d}")


if __name__ == "__main__":
    main()
