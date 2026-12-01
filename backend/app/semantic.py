"""Optional multilingual semantic layer for step detection.

The phrase rules in lexicon.py are precise but miss paraphrases ("he wanted me to keep
the camera running", "ghar walon se baat mat karna"). This layer embeds each clause of
the description with an open multilingual sentence model (via fastembed, ONNX on CPU,
no torch) and compares it with short prototype sentences for every step, written in
English, Hinglish, Hindi and Kannada.

It only adds steps the rules didn't find, and fails soft: any error returns [].
Experimental and OFF by default: on the public benchmark it raised recall (0.82 -> 0.93) but also
false alarms on genuine calls (4% -> 22%). Turn it on with AAWAZ_SEMANTIC=on.
"""
import json
import os
import re
import threading
from pathlib import Path

MODEL_NAME = os.environ.get("AAWAZ_SEMANTIC_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
# Calibrated per script on held-out paraphrases and ordinary (non-scam) calls.
# (threshold, margin): the best step must score >= threshold AND beat the best other label,
# including the neutral "_none" class, by >= margin.
CALIBRATION = {
    "en": (0.60, 0.08),        # English paraphrases land ~0.6-0.7; ordinary calls stay below ~0.58
    "deva": (0.72, 0.05),      # Devanagari Hindi
    "hinglish": (0.85, 0.05),  # romanised Hindi: the model compresses all labels to ~0.8, so be strict
}
# The MiniLM model separates Kannada script poorly (unrelated clauses score > 0.9), so Kannada
# clauses are left to the phrase rules.
_KANNADA = re.compile(r"[ಀ-೿]")
_DEVA = re.compile(r"[ऀ-ॿ]")
_HINGLISH = re.compile(r"\b(hai|hain|tha|thi|ki|ke|ka|ko|ne|mein|aap|usne|bola|boli|kaha|nahi|mat|mujhe|mera|raha|wala|karo|batao|daal|main|kar|dunga|dena|lena|chalte|hum|tum|wo|ye|kya|kal|aaj|bhi|se|pe|par|ho|hoga|gaya|gayi|diya|liya|wahan|yahan|abhi|kuch|sab)\b", re.IGNORECASE)


def _script(piece: str) -> str | None:
    if _KANNADA.search(piece):
        return None
    if _DEVA.search(piece):
        return "deva"
    return "hinglish" if _HINGLISH.search(piece) else "en"
PROTOTYPES = Path(__file__).parent / "data" / "step_prototypes.json"

_lock = threading.Lock()
_model = None
_protos = None  # list of (step, unit-normalised vector)

_SPLIT = re.compile(r"[.!?।,;\n]+|\b(?:and then|and|then|but|phir|fir|aur|lekin)\b|ಮತ್ತು|और|फिर|लेकिन", re.IGNORECASE)


def available() -> bool:
    if os.environ.get("AAWAZ_SEMANTIC", "off").lower() != "on":
        return False
    try:
        import fastembed  # noqa: F401
        return True
    except ImportError:
        return False


def _load():
    global _model, _protos
    with _lock:
        if _model is None:
            import numpy as np
            from fastembed import TextEmbedding

            model = TextEmbedding(MODEL_NAME)
            data = json.loads(PROTOTYPES.read_text(encoding="utf-8"))
            pairs = [(step, s) for step, sents in data.items() for s in sents]
            vecs = np.array(list(model.embed([s for _, s in pairs])))
            vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
            _protos = ([p[0] for p in pairs], vecs)
            _model = model
    return _model, _protos


def clauses(text: str) -> list[tuple[int, int, str]]:
    out, at = [], 0
    for m in list(_SPLIT.finditer(text)) + [None]:
        end = m.start() if m else len(text)
        seg = text[at:end]
        s = len(seg) - len(seg.lstrip())
        piece = seg.strip()
        if len(piece) >= 8:
            out.append((at + s, at + s + len(piece), piece))
        if m:
            at = m.end()
    return out


def find_steps(text: str, already: set[str] | None = None) -> list[dict]:
    already = already or set()
    try:
        import numpy as np

        parts = clauses(text)
        if not parts:
            return []
        model, (steps, protos) = _load()
        vecs = np.array(list(model.embed([p[2] for p in parts])))
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
        sims = vecs @ protos.T  # clauses x prototypes
        best: dict[str, dict] = {}
        labels = sorted(set(steps))
        idx = {l: [k for k, s in enumerate(steps) if s == l] for l in labels}
        for i, (start, end, piece) in enumerate(parts):
            script = _script(piece)
            if script is None:
                continue
            threshold, margin = CALIBRATION[script]
            per = sorted(((float(sims[i, idx[l]].max()), l) for l in labels), reverse=True)
            (score, step), (second, _) = per[0], per[1]
            if step == "_none" or score < threshold or score - second < margin or step in already:
                continue
            if step not in best or score > best[step]["similarity"]:
                best[step] = {"step": step, "start": start, "end": end, "evidence": piece,
                              "via": "semantic", "similarity": round(score, 3)}
        return sorted(best.values(), key=lambda h: h["start"])
    except Exception:
        return []
