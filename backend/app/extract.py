"""Turn a spoken description of a call into an ordered list of steps plus a few facts."""
import re

from . import lexicon
from .steps import STEPS

_DIGITS = str.maketrans("०१२३४५६७८९೦೧೨೩೪೫೬೭೮೯", "01234567890123456789")

_COMPILED = {
    step: [re.compile(p, re.IGNORECASE) for p in lexicon.LATIN.get(step, [])]
    + [re.compile(re.escape(p)) for p in lexicon.INDIC.get(step, [])]
    for step in STEPS
}
_PAID = [re.compile(p, re.IGNORECASE) for p in lexicon.ALREADY_PAID]
_NEG_BEFORE = re.compile(lexicon.NEGATION_BEFORE, re.IGNORECASE)
_NEG_AFTER = re.compile(lexicon.NEGATION_AFTER, re.IGNORECASE)

_SAFETY = re.compile(r"\b(otp|pin|password|cvv)\b|ओटीपी|पिन|ಒಟಿಪಿ|ಓಟಿಪಿ|ಪಿನ್", re.IGNORECASE)
_HINGLISH = re.compile(
    r"\b(hai|hain|tha|thi|ki|ke|ka|ko|ne|mein|aap|aapke|apke|usne|unhone|bola|boli|kaha|nahi|nahin|mujhe|mera|meri|raha|rahe|wala)\b",
    re.IGNORECASE,
)


def detect_language(text: str) -> str:
    if re.search(r"[ಀ-೿]", text):
        return "kn"
    if re.search(r"[ऀ-ॿ]", text):
        return "hi"
    if len(_HINGLISH.findall(text)) >= 3:
        return "hi"
    return "en"


def _negated(text: str, start: int, end: int) -> bool:
    before = text[max(0, start - 30):start]
    after = text[end:end + 20]
    return bool(_NEG_BEFORE.search(before) or _NEG_AFTER.search(after))


def _evidence(text: str, start: int, end: int) -> str:
    s = max(0, start - 30)
    e = min(len(text), end + 30)
    cut = max(text.rfind(c, s, start) for c in ".!?।\n")
    if cut >= 0:
        s = cut + 1
    ends = [i for i in (text.find(c, end, e) for c in ".!?।\n") if i >= 0]
    if ends:
        e = min(ends)
    while s > 0 and text[s - 1] not in " .,!?।\n":
        s -= 1
    while e < len(text) and text[e] not in " .,!?।\n":
        e += 1
    return text[s:e].strip(" ,")


def _amounts(text: str) -> list[int]:
    t = text.translate(_DIGITS)
    found = []
    for m in re.finditer(
        r"(?:₹|rs\.?|inr|rupees?|rupaye)?\s*(\d[\d,]*(?:\.\d+)?)\s*(lakh|lac|लाख|ಲಕ್ಷ|thousand|hazaa?r|हज़ार|हजार|ಸಾವಿರ|k\b)?",
        t,
        re.IGNORECASE,
    ):
        raw, unit = m.group(1), (m.group(2) or "").lower()
        prefix = t[max(0, m.start() - 1):m.start() + 4].lower()
        if not unit and not re.search(r"₹|rs|inr|rup", t[max(0, m.start() - 8):m.end() + 12], re.IGNORECASE):
            continue
        try:
            n = float(raw.replace(",", ""))
        except ValueError:
            continue
        if unit in ("lakh", "lac", "लाख", "ಲಕ್ಷ"):
            n *= 100000
        elif unit:
            n *= 1000
        if 10 <= n <= 10_00_00_000 and not prefix.startswith("+91"):
            found.append(int(n))
    return found


def _phones(text: str) -> list[str]:
    t = text.translate(_DIGITS)
    out = []
    for m in re.finditer(r"(?:\+?91[\s-]?)?([6-9]\d{4})[\s-]?(\d{5})\b", t):
        out.append(f"{m.group(1)} {m.group(2)}")
    return out


def extract(text: str) -> dict:
    """Return steps in the order they appear, with the phrase that triggered each."""
    hits = {}
    for step, patterns in _COMPILED.items():
        for p in patterns:
            for m in p.finditer(text):
                if step in lexicon.NEGATABLE and _negated(text, m.start(), m.end()):
                    continue
                if step == "isolation" and _SAFETY.search(text[max(0, m.start() - 40):m.end() + 40]):
                    continue  # "never tell anyone your OTP" is a bank's safety reminder, not isolation
                if step not in hits or m.start() < hits[step]["start"]:
                    hits[step] = {
                        "step": step,
                        "start": m.start(),
                        "end": m.end(),
                        "evidence": _evidence(text, m.start(), m.end()),
                    }
                break
    # "officer" on its own after a handoff phrase shouldn't count as a new authority claim before it
    ordered = sorted(hits.values(), key=lambda h: h["start"])

    # Optional: catch paraphrases the phrase rules miss (open multilingual sentence model).
    from . import semantic
    if semantic.available():
        extra = semantic.find_steps(text, set(hits))
        for h in extra:
            hits[h["step"]] = h
        if extra:
            ordered = sorted(hits.values(), key=lambda h: h["start"])

    agency = next((name for p, name in lexicon.AGENCIES if re.search(p, text, re.IGNORECASE)), None)
    apps = [name for p, name in lexicon.APPS if re.search(p, text, re.IGNORECASE)]
    return {
        "steps": ordered,
        "sequence": [h["step"] for h in ordered],
        "agency": agency,
        "apps": apps,
        "amounts": _amounts(text),
        "phones": _phones(text),
        "already_paid": any(p.search(text) for p in _PAID),
        "language": detect_language(text),
    }
