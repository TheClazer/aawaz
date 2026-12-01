"""How early does AAWAZ recognise a script?

For each seeded script, feed the call step by step (only the steps heard so far) and find the first
step at which AAWAZ both flags the call and matches the right script. Lead time = how many steps
that is before the first costly ask (money, OTP, remote-access app, bank/Aadhaar details, video call).

Run from backend/:  python tools/lead_time.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["AAWAZ_DB"] = os.path.join(tempfile.mkdtemp(), "lead.db")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import matcher, store  # noqa: E402

COSTLY = {"payment", "otp", "remote_app", "personal_info", "video"}

store.init(reset=True)
seed = json.loads((Path(__file__).resolve().parents[1] / "app" / "data" / "seed_scripts.json").read_text(encoding="utf-8"))
rows = []
for s in seed:
    steps = s["steps"]
    first_cost = next(i for i, t in enumerate(steps) if t in COSTLY)
    flagged_at = None
    for k in range(1, len(steps) + 1):
        prefix = steps[:k]
        m = matcher.best_match(prefix, s["agencies"][0] if s["agencies"] else None)
        if m and m["script"]["id"] == s["id"] and matcher.risk(prefix) in ("high", "caution"):
            flagged_at = k - 1
            break
    lead = (first_cost - flagged_at) if flagged_at is not None else None
    rows.append((s["name"], flagged_at, first_cost, lead))

print(f"{'Script':45} {'Recognised at step':>18} {'First costly ask':>17} {'Steps of warning':>17}")
for name, f, c, lead in rows:
    print(f"{name:45} {('-' if f is None else f + 1):>18} {c + 1:>17} {('-' if lead is None else lead):>17}")
leads = [r[3] for r in rows if r[3] is not None]
ahead = sum(1 for x in leads if x > 0)
print(f"\nAverage warning before the first costly ask: {sum(leads) / len(leads):.1f} steps "
      f"({ahead}/{len(rows)} scripts recognised before their first costly ask)")
