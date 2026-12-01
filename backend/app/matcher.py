"""Match a call's step sequence against known scripts, and learn from shared reports."""
import time

from . import store
from .steps import RED_FLAGS, weight

MATCH_THRESHOLD = 0.5


def _lcs(a: list[str], b: list[str]) -> int:
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            dp[i + 1][j + 1] = dp[i][j] + 1 if x == y else max(dp[i][j + 1], dp[i + 1][j])
    return dp[-1][-1]


def score(user: list[str], script: list[str]) -> dict:
    """How well a call fits a script, and how far into the script the caller has got."""
    u = [s for s in user if s != "callback"]
    common = [s for s in u if s in script]
    if len(common) < 2:
        return {"score": 0.0, "position": -1}
    w_user = sum(weight(s) for s in u) or 1
    coverage = sum(weight(s) for s in common) / w_user
    position = max(script.index(s) for s in common)
    prefix = script[: position + 1]
    w_prefix = sum(weight(s) for s in prefix) or 1
    prefix_cov = sum(weight(s) for s in prefix if s in common) / w_prefix
    order = _lcs(common, [s for s in script if s in common]) / len(common)
    return {"score": round(0.45 * coverage + 0.35 * prefix_cov + 0.2 * order, 3), "position": position}


def risk(sequence: list[str]) -> str:
    s = set(sequence)
    pressure = s & {"threat", "urgency", "isolation"}
    asks = s & {"payment", "otp", "remote_app", "personal_info"}
    if s & {"video", "remote_app", "otp"}:
        return "high"
    if ("authority" in s or "lure" in s) and asks:
        return "high"
    if "isolation" in s and ("authority" in s or asks):
        return "high"
    if ("authority" in s or "lure" in s) and pressure:
        return "caution"
    if asks or len(pressure) >= 2:
        return "caution"
    return "low"


def best_match(sequence: list[str], agency: str | None = None) -> dict | None:
    best = None
    for s in store.scripts():
        types = [st["type"] for st in s["steps"]]
        r = score(sequence, types)
        if r["score"] and agency and agency in s.get("agencies", []):
            r["score"] = round(r["score"] + 0.1, 3)  # who they claim to be is a tie-breaker, never the match
        if r["score"] >= MATCH_THRESHOLD and (best is None or r["score"] > best["score"]):
            best = {"script": s, **r}
    return best


def view(match: dict, extracted: dict) -> dict:
    """Lay the script out step by step: heard, you-are-here, likely next, later."""
    script = match["script"]
    heard = {h["step"]: h for h in extracted["steps"]}
    pos = match["position"]
    steps, next_found = [], False
    now = time.time()
    for i, st in enumerate(script["steps"]):
        t = st["type"]
        if t in heard:
            state = "here" if i == pos else "heard"
        elif i > pos and not next_found:
            state, next_found = "next", True
        elif i > pos:
            state = "later"
        else:
            state = "skipped"
        steps.append({
            "type": t,
            "state": state,
            "evidence": heard[t]["evidence"] if t in heard else None,
            "source": st["source"],
            "reports": st.get("reports", 0),
            "added_at": st.get("added_at"),
            "is_new": st["source"] == "reported" and now - st.get("added_at", 0) < 24 * 3600,
        })
    extra = [h for h in extracted["steps"] if h["step"] not in {st["type"] for st in script["steps"]} and h["step"] != "callback"]
    return {
        "id": script["id"],
        "name": script["name"],
        "summary": script["summary"],
        "source": script["source"],
        "origin": script["origin"],
        "score": match["score"],
        "position": pos + 1,
        "total": len(script["steps"]),
        "steps": steps,
        "extra": [{"type": h["step"], "evidence": h["evidence"]} for h in extra],
        "reports_today": script["reports_today"],
        "reports_total": script["reports_total"],
        "languages": script["languages"],
        "first_report": script["first_report"],
    }


def learn(sequence: list[str], language: str, agency: str | None) -> dict:
    """Store an anonymous report. New steps get added to the matched script; an unknown
    pattern with clear warning signs starts a new script."""
    match = best_match(sequence, agency)
    added = []
    now = time.time()
    if match:
        script = match["script"]
        types = [st["type"] for st in script["steps"]]
        for i, t in enumerate(sequence):
            if t in types:
                st = script["steps"][types.index(t)]
                st["reports"] = st.get("reports", 0) + 1
                continue
            if weight(t) < 1.0:
                continue  # low-signal steps (deadline, call-back) aren't added from a single report
            # insert after the closest earlier step from this call that the script already has
            prev = [types.index(p) for p in sequence[:i] if p in types]
            at = max(prev) + 1 if prev else 0
            script["steps"].insert(at, {"type": t, "source": "reported", "reports": 1, "added_at": now, "first_lang": language})
            types.insert(at, t)
            added.append(t)
        store.save_script(script)
        store.add_report(script["id"], language, sequence, agency)
        return {"script_id": script["id"], "added_steps": added, "created": False}

    if risk(sequence) == "high":
        sid = store.new_id()
        store.save_script({
            "id": sid,
            "name": "New pattern" + (f" ({agency})" if agency else ""),
            "summary": "Not in any public advisory yet. Built from what people have reported.",
            "source": "Reported by AAWAZ users",
            "origin": "reported",
            "agencies": [agency] if agency else [],
            "steps": [{"type": t, "source": "reported", "reports": 1, "added_at": now, "first_lang": language}
                      for t in dict.fromkeys(s for s in sequence if s != "callback")],
            "created_at": now,
        })
        store.add_report(sid, language, sequence, agency)
        return {"script_id": sid, "added_steps": [], "created": True}
    return {"script_id": None, "added_steps": [], "created": False}
