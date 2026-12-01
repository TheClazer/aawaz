from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import advice, drill, matcher, report, store, stt
from .extract import extract
from .steps import LANGS, label

app = FastAPI(title="AAWAZ")
store.init()

STATIC = Path(__file__).resolve().parents[2] / "frontend" / "dist"


class AnalyzeIn(BaseModel):
    text: str
    lang: str | None = None


class ShareIn(BaseModel):
    text: str
    lang: str | None = None


class ReportStartIn(BaseModel):
    text: str
    lang: str | None = None


class ReportAnswerIn(BaseModel):
    slots: dict
    context: dict
    field: str
    answer: str
    lang: str = "en"


def _lang(text: str, hint: str | None, detected: str) -> str:
    return hint if hint in LANGS else detected


def analyze_text(text: str, lang_hint: str | None) -> dict:
    ex = extract(text)
    lang = _lang(text, lang_hint, ex["language"])
    r = matcher.risk(ex["sequence"])
    m = matcher.best_match(ex["sequence"], ex["agency"])
    view = matcher.view(m, ex) if m else None
    if view and r == "low":
        r = "caution"
    return {
        "language": lang,
        "risk": r,
        "heard": [{**h, "label": label(h["step"], lang), "label_en": label(h["step"], "en")} for h in ex["steps"]],
        "match": view,
        "facts": {k: ex[k] for k in ("agency", "apps", "amounts", "phones", "already_paid")},
        "advice": advice.build(lang, r, view, ex),
    }


@app.get("/api/health")
def health():
    return {"ok": True, "whisper": stt.available(), "whisper_model": stt.MODEL_SIZE, **store.totals()}


@app.get("/api/scripts")
def scripts():
    out = []
    for s in store.scripts():
        out.append({
            "id": s["id"], "name": s["name"], "summary": s["summary"], "origin": s["origin"],
            "source": s["source"],
            "steps": [{"type": st["type"], "label": label(st["type"], "en"), "source": st["source"]} for st in s["steps"]],
            "reports_today": s["reports_today"], "languages": s["languages"], "recent": s["recent"],
            "agencies": s.get("agencies", []),
        })
    return {**store.totals(), "scripts": out}


@app.post("/api/analyze")
def analyze(body: AnalyzeIn):
    return analyze_text(body.text, body.lang)


@app.post("/api/share")
def share(body: ShareIn):
    ex = extract(body.text)
    lang = _lang(body.text, body.lang, ex["language"])
    result = matcher.learn(ex["sequence"], lang, ex["agency"])
    result["added_labels"] = [label(t, "en") for t in result["added_steps"]]
    result["analysis"] = analyze_text(body.text, body.lang)
    result.update(store.totals())
    return result


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...), lang: str = Form("")):
    if not stt.available():
        raise HTTPException(503, "On-device speech recognition is not installed")
    data = await audio.read()
    if len(data) < 2000:
        raise HTTPException(400, "Recording too short")
    return stt.transcribe(data, lang or None)


@app.post("/api/report/start")
def report_start(body: ReportStartIn):
    ex = extract(body.text)
    lang = _lang(body.text, body.lang, ex["language"])
    m = matcher.best_match(ex["sequence"], ex["agency"])
    out = report.start(ex, matcher.view(m, ex) if m else None, lang)
    out["language"] = lang
    return out


@app.post("/api/report/answer")
def report_answer(body: ReportAnswerIn):
    return report.answer(body.slots, body.context, body.field, body.answer, body.lang)


class JudgeIn(BaseModel):
    step: str
    reply: str
    lang: str = "en"


@app.get("/api/drill/{script_id}")
def drill_script(script_id: str, lang: str = "en"):
    d = drill.script(script_id, lang)
    if not d:
        raise HTTPException(404, "Unknown script")
    return d


@app.post("/api/drill/judge")
def drill_judge(body: JudgeIn):
    return drill.judge(body.step, body.reply, body.lang)


@app.post("/api/demo/reset")
def demo_reset():
    store.init(reset=True)
    return store.totals()


if STATIC.exists():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

    @app.get("/{path:path}")
    def spa(path: str):
        f = STATIC / path
        return FileResponse(f if path and f.is_file() else STATIC / "index.html")
