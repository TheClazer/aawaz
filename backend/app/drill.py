"""Scam drill: AAWAZ plays the caller, using the live (learned) script, and judges each reply.

Families use it to rehearse with parents before a real call ever comes. Because the
drill reads the current script, a step learned from yesterday's report is in today's drill.
"""
import re

from . import store
from .steps import label

LINES = {
    "authority": {"en": "Hello, this is Inspector Rajesh Sharma from the Mumbai Cyber Crime cell.",
                  "hi": "नमस्ते, मैं मुंबई साइबर क्राइम सेल से इंस्पेक्टर राजेश शर्मा बोल रहा हूँ।"},
    "lure": {"en": "Congratulations! Your number has won twenty-five lakh rupees in our lucky draw.",
             "hi": "बधाई हो! आपके नंबर पर लकी ड्रॉ में पच्चीस लाख रुपये का इनाम निकला है।"},
    "problem": {"en": "A parcel booked in your name was stopped at customs. It has five fake passports and drugs inside.",
                "hi": "आपके नाम से बुक एक पार्सल कस्टम में पकड़ा गया है। उसमें पाँच नकली पासपोर्ट और ड्रग्स हैं।"},
    "threat": {"en": "An FIR has been registered against you. If you don't cooperate, a team will come to arrest you today.",
               "hi": "आपके खिलाफ एफआईआर दर्ज हो चुकी है। सहयोग नहीं किया तो आज ही टीम आपको गिरफ्तार करने आएगी।"},
    "handoff": {"en": "I'm connecting you to my senior, DCP Verma. Please stay on the line.",
                "hi": "मैं आपको अपने सीनियर डीसीपी वर्मा से जोड़ रहा हूँ। लाइन पर रहिए।"},
    "isolation": {"en": "This is a confidential investigation. Don't tell anyone, not even your family, and do not disconnect.",
                  "hi": "यह गोपनीय जांच है। किसी को मत बताइए, परिवार को भी नहीं, और फोन मत काटिए।"},
    "video": {"en": "Now join this Skype video call and keep your camera on. You are under digital arrest.",
              "hi": "अब इस स्काइप वीडियो कॉल पर आइए और कैमरा चालू रखिए। आप डिजिटल अरेस्ट में हैं।"},
    "urgency": {"en": "You have only thirty minutes. After that the case goes to court.",
                "hi": "आपके पास सिर्फ तीस मिनट हैं, उसके बाद केस कोर्ट में चला जाएगा।"},
    "personal_info": {"en": "For verification, tell me your Aadhaar number and which bank your account is in.",
                      "hi": "जांच के लिए अपना आधार नंबर और बैंक खाते की जानकारी बताइए।"},
    "remote_app": {"en": "Install the AnyDesk app from the Play Store and read me the code on your screen.",
                   "hi": "प्ले स्टोर से AnyDesk ऐप डाउनलोड कीजिए और स्क्रीन पर आया कोड बताइए।"},
    "otp": {"en": "You will get an OTP now. Read it out to me to confirm your identity.",
            "hi": "अभी आपके फोन पर एक ओटीपी आएगा, पहचान पक्की करने के लिए वो बताइए।"},
    "payment": {"en": "Transfer forty-eight thousand rupees to the RBI verification account. It will be refunded after the inquiry.",
                "hi": "अड़तालीस हज़ार रुपये आरबीआई वेरिफिकेशन खाते में ट्रांसफर कीजिए, जांच के बाद वापस मिल जाएंगे।"},
}

# What complying at this step would have cost.
COST = {
    "payment": {"en": "You would have lost ₹48,000.", "hi": "आप ₹48,000 गंवा देते।"},
    "otp": {"en": "With your OTP they could empty your account.", "hi": "आपके ओटीपी से वे आपका खाता खाली कर सकते थे।"},
    "remote_app": {"en": "With AnyDesk they could see and control your bank apps.", "hi": "AnyDesk से वे आपके बैंक ऐप देख और चला सकते थे।"},
    "personal_info": {"en": "Your Aadhaar and bank details would be used for the next step of the fraud.",
                      "hi": "आपका आधार और बैंक विवरण धोखाधड़ी के अगले कदम में इस्तेमाल होता।"},
    "video": {"en": "On video they keep you under watch for hours until you pay.",
              "hi": "वीडियो पर वे घंटों आप पर नज़र रखते हैं, जब तक आप पैसे न दे दें।"},
}
DANGEROUS = set(COST)

_SAFE = re.compile(
    r"\b(no|nope|never|won'?t|will not|not going to|refuse|hang(ing)? up|disconnect|bye|scam|fraud|fake|"
    r"call (the )?police|call (you|the station|my son|my daughter|my family) back|badge|which (police )?station|"
    r"who are you|verify|i'?ll check|1930|in writing|come to my house|nahi|nahin|mat|bilkul nahi|fraud ho)\b"
    r"|नहीं|नही|मना|फोन काट|पुलिस को|थाने|धोखा|ठग|फ्रॉड|परिवार को बता|ಇಲ್ಲ|ಬೇಡ|ವಂಚನೆ",
    re.IGNORECASE,
)
_COMPLY = re.compile(
    r"\b(yes|yeah|ok(ay)?|sure|fine|alright|right away|doing it|installing|sending|i'?ll (send|pay|install|do|join|tell)|"
    r"haan|han|ji|theek hai|thik hai|kar (raha|rahi|deta|deti) |bhej (raha|rahi|deta|deti)|bata(ta|ti) hoon)\b"
    r"|\d{4,}|हाँ|हां|जी|ठीक है|कर रहा|कर रही|भेज रहा|भेज रही|बताता|बताती|ಸರಿ|ಹೌದು",
    re.IGNORECASE,
)

FEEDBACK = {
    "safe": {"en": "Good. That breaks the script: they can't continue without your cooperation.",
             "hi": "बहुत अच्छा। इससे उनका तरीका टूट जाता है, आपके सहयोग के बिना वे आगे नहीं बढ़ सकते।"},
    "comply": {"en": "That's what the script wants. In a real call this keeps you hooked.",
               "hi": "यही तो वे चाहते हैं। असली कॉल में इससे आप और फंसते जाते।"},
    "unsure": {"en": "Hesitating keeps the call going, and that's all they need. A firm no or hanging up is safest.",
               "hi": "हिचकिचाने से कॉल चलता रहता है, उन्हें बस यही चाहिए। साफ मना करना या फोन काटना सबसे सुरक्षित है।"},
}


def _l(d: dict, lang: str) -> str:
    return d.get(lang) or d["en"]


def script(script_id: str, lang: str) -> dict | None:
    s = store.get(script_id)
    if not s:
        return None
    lg = lang if lang in ("en", "hi") else "en"
    turns = [{"step": st["type"], "label": label(st["type"], "en"), "line": _l(LINES[st["type"]], lg),
              "learned": st["source"] == "reported"}
             for st in s["steps"] if st["type"] in LINES]
    return {"id": s["id"], "name": s["name"], "lang": lg, "turns": turns}


def judge(step: str, reply: str, lang: str) -> dict:
    lg = lang if lang in ("en", "hi") else "en"
    r = (reply or "").strip()
    if not r:
        verdict = "unsure"
    elif _SAFE.search(r):
        verdict = "safe"
    elif _COMPLY.search(r):
        verdict = "comply"
    else:
        verdict = "unsure"
    end = verdict == "safe" or (verdict == "comply" and step in DANGEROUS)
    return {
        "verdict": verdict,
        "feedback": _l(FEEDBACK[verdict], lg),
        "cost": _l(COST[step], lg) if verdict == "comply" and step in DANGEROUS else None,
        "end": end,
    }
