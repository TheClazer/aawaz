"""Voice Q&A that builds the details the 1930 helpline and cybercrime.gov.in ask for."""
import re
from datetime import datetime

from .steps import label

Q = {
    "when": {
        "en": "When did the call happen? Roughly is fine, like 'today at 3 pm'.",
        "hi": "कॉल कब आया था? मोटे तौर पर बताइए, जैसे 'आज दोपहर 3 बजे'।",
        "kn": "ಕರೆ ಯಾವಾಗ ಬಂತು? ಅಂದಾಜಾಗಿ ಹೇಳಿ, ಉದಾ. 'ಇಂದು ಮಧ್ಯಾಹ್ನ 3 ಗಂಟೆಗೆ'.",
    },
    "number": {
        "en": "What number did they call from? Say 'I don't know' if you don't have it.",
        "hi": "किस नंबर से कॉल आया था? अगर नहीं पता तो 'पता नहीं' कहिए।",
        "kn": "ಯಾವ ಸಂಖ್ಯೆಯಿಂದ ಕರೆ ಬಂತು? ಗೊತ್ತಿಲ್ಲದಿದ್ದರೆ 'ಗೊತ್ತಿಲ್ಲ' ಎನ್ನಿ.",
    },
    "lost": {
        "en": "Did you send any money?",
        "hi": "क्या आपने कोई पैसे भेजे?",
        "kn": "ನೀವು ಹಣ ಕಳುಹಿಸಿದ್ದೀರಾ?",
    },
    "amount": {
        "en": "How much did you send?",
        "hi": "कितने पैसे भेजे?",
        "kn": "ಎಷ್ಟು ಹಣ ಕಳುಹಿಸಿದ್ದೀರಿ?",
    },
    "mode": {
        "en": "How did you pay? For example UPI, bank transfer or card.",
        "hi": "पैसे कैसे भेजे? जैसे UPI, बैंक ट्रांसफर या कार्ड।",
        "kn": "ಹೇಗೆ ಪಾವತಿಸಿದ್ದೀರಿ? ಉದಾ. UPI, ಬ್ಯಾಂಕ್ ಟ್ರಾನ್ಸ್‌ಫರ್ ಅಥವಾ ಕಾರ್ಡ್.",
    },
    "txn": {
        "en": "Do you have the transaction ID or UTR number? Read it out, or say 'skip'.",
        "hi": "क्या आपके पास ट्रांजैक्शन आईडी या UTR नंबर है? पढ़कर बताइए, या 'छोड़ दो' कहिए।",
        "kn": "ವಹಿವಾಟು ಐಡಿ ಅಥವಾ UTR ಸಂಖ್ಯೆ ಇದೆಯೇ? ಓದಿ ಹೇಳಿ, ಅಥವಾ 'ಬಿಡಿ' ಎನ್ನಿ.",
    },
}

DONE = {
    "en": "Your report is ready. I've read it back below. Call 1930 and keep this text ready to paste on cybercrime.gov.in.",
    "hi": "आपकी रिपोर्ट तैयार है। 1930 पर कॉल करें और यह टेक्स्ट cybercrime.gov.in पर डालने के लिए तैयार रखें।",
    "kn": "ನಿಮ್ಮ ವರದಿ ಸಿದ್ಧವಾಗಿದೆ. 1930ಗೆ ಕರೆ ಮಾಡಿ, ಈ ಪಠ್ಯವನ್ನು cybercrime.gov.in ನಲ್ಲಿ ಹಾಕಲು ಸಿದ್ಧವಾಗಿಡಿ.",
}
DONE_NOLOSS = {
    "en": "Your report is ready. Since no money was lost, you can report the number on Sanchar Saathi's Chakshu page, and keep this text for cybercrime.gov.in.",
    "hi": "आपकी रिपोर्ट तैयार है। पैसे नहीं गए हैं, तो आप इस नंबर की शिकायत संचार साथी के चक्षु पेज पर कर सकते हैं।",
    "kn": "ನಿಮ್ಮ ವರದಿ ಸಿದ್ಧವಾಗಿದೆ. ಹಣ ಹೋಗಿಲ್ಲದ ಕಾರಣ, ಈ ಸಂಖ್ಯೆಯನ್ನು ಸಂಚಾರ್ ಸಾಥಿಯ ಚಕ್ಷು ಪುಟದಲ್ಲಿ ವರದಿ ಮಾಡಬಹುದು.",
}

ORDER = ["when", "number", "lost", "amount", "mode", "txn"]

_SKIP = re.compile(r"skip|don'?t know|not sure|no idea|pata nahi|पता नहीं|छोड़|ಗೊತ್ತಿಲ್ಲ|ಬಿಡಿ", re.IGNORECASE)
_NO = re.compile(r"^\s*(no|nope|nahi|nahin|नहीं|नही|ಇಲ್ಲ|ನಹಿ)\b|didn'?t|did not|not sent|नहीं भेजे|ಕಳುಹಿಸಿಲ್ಲ", re.IGNORECASE)
_YES = re.compile(r"\b(yes|yeah|yep|haan|han|ha|sent|paid)\b|हाँ|हां|हा|भेजे|ಹೌದು|ಕಳುಹಿಸಿದೆ", re.IGNORECASE)
_DIGITS = str.maketrans("०१२३४५६७८९೦೧೨೩೪೫೬೭೮೯", "01234567890123456789")


def _amount(text: str):
    t = text.translate(_DIGITS).lower()
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(lakh|lac|लाख|ಲಕ್ಷ|thousand|hazaa?r|हज़ार|हजार|ಸಾವಿರ|k\b)?", t)
    if not m:
        return None
    n = float(m.group(1).replace(",", ""))
    unit = m.group(2) or ""
    if unit in ("lakh", "lac", "लाख", "ಲಕ್ಷ"):
        n *= 100000
    elif unit:
        n *= 1000
    return int(n)


def _mode(text: str):
    t = text.lower()
    if re.search(r"upi|gpay|google ?pay|phone ?pe|paytm|bhim|यूपीआई|ಯುಪಿಐ", t):
        return "UPI"
    if re.search(r"neft|imps|rtgs|bank|net ?banking|बैंक|ಬ್ಯಾಂಕ್", t):
        return "Bank transfer"
    if re.search(r"card|कार्ड|ಕಾರ್ಡ್", t):
        return "Card"
    if re.search(r"cash|नकद|ನಗದು", t):
        return "Cash"
    return text.strip()[:40] or None


def parse(field: str, answer: str):
    a = (answer or "").strip()
    if field in ("number", "txn", "amount", "when") and _SKIP.search(a):
        return "Not known"
    if field == "lost":
        if _NO.search(a):
            return "No"
        return "Yes" if _YES.search(a) else None
    if field == "number":
        digits = re.sub(r"\D", "", a.translate(_DIGITS))
        digits = digits[-10:] if len(digits) >= 10 else digits
        return f"{digits[:5]} {digits[5:]}" if len(digits) == 10 else (a or None)
    if field == "amount":
        n = _amount(a)
        return f"₹{n:,}" if n else None
    if field == "mode":
        return _mode(a)
    if field == "txn":
        m = re.search(r"[A-Za-z0-9]{6,}", re.sub(r"[\s-]", "", a.translate(_DIGITS)))
        return m.group(0).upper() if m else (a or None)
    return a or None


def next_field(slots: dict):
    for f in ORDER:
        if f in ("amount", "mode", "txn") and slots.get("lost") != "Yes":
            continue
        if not slots.get(f):
            return f
    return None


def question(field: str, lang: str) -> str:
    return Q[field].get(lang, Q[field]["en"])


def start(extracted: dict, match: dict | None, lang: str) -> dict:
    slots = {}
    if extracted.get("phones"):
        slots["number"] = extracted["phones"][0]
    if extracted.get("already_paid"):
        slots["lost"] = "Yes"
    context = {
        "script": match["name"] if match else None,
        "agency": extracted.get("agency"),
        "steps": [s for s in extracted["sequence"] if s != "callback"],
        "apps": extracted.get("apps", []),
    }
    f = next_field(slots)
    return {"slots": slots, "context": context, "field": f, "question": question(f, lang) if f else None}


def answer(slots: dict, context: dict, field: str, text: str, lang: str) -> dict:
    value = parse(field, text)
    retry = value is None
    if not retry:
        slots[field] = value
    f = field if retry else next_field(slots)
    if f:
        return {"slots": slots, "context": context, "field": f, "question": question(f, lang), "retry": retry}
    lost = slots.get("lost") == "Yes"
    return {
        "slots": slots,
        "context": context,
        "field": None,
        "question": None,
        "done": (DONE if lost else DONE_NOLOSS).get(lang, DONE["en"]),
        "report": render(slots, context),
        "money_lost": lost,
    }


def render(slots: dict, context: dict) -> str:
    what = "; ".join(label(s, "en").lower() for s in context.get("steps", []))
    lines = [
        "Suspected fraud call: " + (context.get("script") or "pattern not yet known"),
        f"Date and time of call: {slots.get('when', 'Not known')}",
        f"Caller's number: {slots.get('number', 'Not known')}",
        f"Caller claimed to be from: {context.get('agency') or 'Not stated'}",
        f"What the caller did: {what or 'Not recorded'}",
    ]
    if context.get("apps"):
        lines.append("Apps mentioned: " + ", ".join(context["apps"]))
    if slots.get("lost") == "Yes":
        lines += [
            f"Money lost: Yes, {slots.get('amount', 'amount not known')}",
            f"Payment method: {slots.get('mode', 'Not known')}",
            f"Transaction ID / UTR: {slots.get('txn', 'Not known')}",
        ]
    else:
        lines.append("Money lost: No")
    lines.append(f"Prepared with AAWAZ on {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    return "\n".join(lines)
