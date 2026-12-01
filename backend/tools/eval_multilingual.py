"""Evaluate AAWAZ on 36 hand-written retellings: 12 each in Hindi (incl. Hinglish), English and Kannada.

Per language: 8 scams across the 5 seeded scripts, and 4 legitimate calls.
Cases were written before running the detector and were not edited to make them pass.

Usage (from backend/):  python tools/eval_multilingual.py
"""
import json
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("AAWAZ_DB", os.path.join(tempfile.mkdtemp(), "eval.db"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import store  # noqa: E402
from app.main import analyze_text  # noqa: E402

CASES = Path(__file__).parent / "data" / "multilingual_cases.json"


def main():
    store.init(reset=True)  # seeded scripts only, no learned steps
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    per = defaultdict(lambda: {"scam": 0, "flagged": 0, "matched": 0, "legit": 0, "fp": 0, "lang_ok": 0, "n": 0})
    failures = []
    for c in cases:
        r = analyze_text(c["text"], None)  # language detected automatically
        flagged = r["risk"] in ("high", "caution")
        got = r["match"]["id"] if r["match"] else None
        p = per[c["lang"]]
        p["n"] += 1
        p["lang_ok"] += r["language"] == c["lang"]
        if c["expected"]:
            p["scam"] += 1
            p["flagged"] += flagged
            p["matched"] += got == c["expected"]
            if not flagged or got != c["expected"]:
                failures.append((c["id"], c["expected"], got, r["risk"], [h["step"] for h in r["heard"]]))
        else:
            p["legit"] += 1
            p["fp"] += flagged
            if flagged:
                failures.append((c["id"], None, got, r["risk"], [h["step"] for h in r["heard"]]))

    tot = defaultdict(int)
    print(f"{'lang':5s} {'scams flagged':>14s} {'right script':>13s} {'legit flagged':>14s} {'language detected':>18s}")
    for lang in ("hi", "en", "kn"):
        p = per[lang]
        for k, v in p.items():
            tot[k] += v
        print(f"{lang:5s} {p['flagged']:>7d}/{p['scam']:<6d} {p['matched']:>6d}/{p['scam']:<6d} "
              f"{p['fp']:>7d}/{p['legit']:<6d} {p['lang_ok']:>9d}/{p['n']}")
    print(f"{'all':5s} {tot['flagged']:>7d}/{tot['scam']:<6d} {tot['matched']:>6d}/{tot['scam']:<6d} "
          f"{tot['fp']:>7d}/{tot['legit']:<6d} {tot['lang_ok']:>9d}/{tot['n']}")
    correct = tot["flagged"] + (tot["legit"] - tot["fp"])
    print(f"\nFlag accuracy (scam flagged, legit not flagged): {correct}/{tot['n']} = {correct / tot['n']:.0%}")
    print(f"Script-match accuracy on scams: {tot['matched']}/{tot['scam']} = {tot['matched'] / tot['scam']:.0%}")
    print("\nMisses and false alarms (id, expected, got, risk, steps):")
    for f in failures:
        print("  ", f)


if __name__ == "__main__":
    main()
