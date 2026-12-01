"""SQLite storage for scripts and anonymous reports.

A report holds only step codes, the language and the claimed agency type.
No transcript, phone number or amount is ever stored.
"""
import json
import os
import sqlite3
import time
import uuid
from pathlib import Path

DB_PATH = Path(os.environ.get("AAWAZ_DB", Path(__file__).resolve().parents[1] / "aawaz.db"))
SEED = Path(__file__).parent / "data" / "seed_scripts.json"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init(reset: bool = False) -> None:
    with _conn() as c:
        if reset:
            c.execute("DROP TABLE IF EXISTS scripts")
            c.execute("DROP TABLE IF EXISTS reports")
        c.execute(
            "CREATE TABLE IF NOT EXISTS scripts (id TEXT PRIMARY KEY, name TEXT, summary TEXT, source TEXT,"
            " origin TEXT, steps TEXT, created_at REAL, agencies TEXT DEFAULT '[]')"
        )
        c.execute(
            "CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, script_id TEXT, created_at REAL,"
            " language TEXT, sequence TEXT, agency TEXT)"
        )
        if c.execute("SELECT COUNT(*) FROM scripts").fetchone()[0] == 0:
            now = time.time()
            for s in json.loads(SEED.read_text(encoding="utf-8")):
                steps = [{"type": t, "source": "advisory", "reports": 0, "added_at": now} for t in s["steps"]]
                c.execute(
                    "INSERT INTO scripts VALUES (?,?,?,?,?,?,?,?)",
                    (s["id"], s["name"], s["summary"], s["source"], "advisory", json.dumps(steps), now,
                     json.dumps(s.get("agencies", []))),
                )


def scripts() -> list[dict]:
    with _conn() as c:
        rows = c.execute("SELECT * FROM scripts ORDER BY created_at").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["steps"] = json.loads(d["steps"])
        d["agencies"] = json.loads(d.get("agencies") or "[]")
        d.update(_report_stats(d["id"]))
        out.append(d)
    return out


def get(script_id: str) -> dict | None:
    return next((s for s in scripts() if s["id"] == script_id), None)


def _report_stats(script_id: str) -> dict:
    since = time.time() - 24 * 3600
    with _conn() as c:
        rows = c.execute(
            "SELECT language, created_at, sequence, agency FROM reports WHERE script_id=? ORDER BY created_at", (script_id,)
        ).fetchall()
    today = [r for r in rows if r["created_at"] >= since]
    return {
        "reports_total": len(rows),
        "reports_today": len(today),
        "languages": sorted({r["language"] for r in rows}),
        "first_report": {k: rows[0][k] for k in ("language", "created_at")} if rows else None,
        "recent": [{"language": r["language"], "created_at": r["created_at"], "sequence": json.loads(r["sequence"]),
                    "agency": r["agency"]} for r in rows[-6:]][::-1],
        "last_report": {k: rows[-1][k] for k in ("language", "created_at")} if rows else None,
    }


def save_script(script: dict) -> None:
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO scripts VALUES (?,?,?,?,?,?,?,?)",
            (script["id"], script["name"], script["summary"], script.get("source", ""), script["origin"],
             json.dumps(script["steps"]), script.get("created_at", time.time()),
             json.dumps(script.get("agencies", []))),
        )


def add_report(script_id: str, language: str, sequence: list[str], agency: str | None) -> str:
    rid = uuid.uuid4().hex[:12]
    with _conn() as c:
        c.execute(
            "INSERT INTO reports VALUES (?,?,?,?,?,?)",
            (rid, script_id, time.time(), language, json.dumps(sequence), agency),
        )
    return rid


def totals() -> dict:
    with _conn() as c:
        n_scripts = c.execute("SELECT COUNT(*) FROM scripts").fetchone()[0]
        n_reports = c.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
        today = c.execute("SELECT COUNT(*) FROM reports WHERE created_at>=?", (time.time() - 86400,)).fetchone()[0]
    return {"scripts": n_scripts, "reports": n_reports, "reports_today": today}


def new_id() -> str:
    return "reported-" + uuid.uuid4().hex[:8]
