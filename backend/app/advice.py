"""What AAWAZ says back, in the language the person spoke."""
import time

from .steps import LANG_NAMES, label

NEXT = {
    "video": {
        "en": "Next, they'll likely ask you to join a video call and stay on camera. No police or government agency questions or arrests anyone over a video call.",
        "hi": "अगला कदम: वे आपको वीडियो कॉल पर आने और कैमरे के सामने बने रहने को कहेंगे। कोई भी पुलिस या सरकारी एजेंसी वीडियो कॉल पर पूछताछ या गिरफ्तारी नहीं करती।",
        "kn": "ಮುಂದೆ ಅವರು ನಿಮ್ಮನ್ನು ವಿಡಿಯೋ ಕರೆಗೆ ಬಂದು ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಇರಲು ಹೇಳಬಹುದು. ಯಾವುದೇ ಪೊಲೀಸ್ ಅಥವಾ ಸರ್ಕಾರಿ ಸಂಸ್ಥೆ ವಿಡಿಯೋ ಕರೆಯಲ್ಲಿ ವಿಚಾರಣೆ ಅಥವಾ ಬಂಧನ ಮಾಡುವುದಿಲ್ಲ.",
    },
    "payment": {
        "en": "Next, they'll likely ask you to transfer money to 'verify' you or settle the case. No agency asks you to move money to prove you're innocent.",
        "hi": "अगला कदम: वे 'जांच' या केस निपटाने के नाम पर पैसे ट्रांसफर करने को कहेंगे। कोई भी एजेंसी बेगुनाही साबित करने के लिए पैसे नहीं मांगती।",
        "kn": "ಮುಂದೆ ಅವರು 'ಪರಿಶೀಲನೆ' ಅಥವಾ ಕೇಸ್ ಮುಗಿಸುವ ನೆಪದಲ್ಲಿ ಹಣ ವರ್ಗಾಯಿಸಲು ಹೇಳಬಹುದು. ಯಾವುದೇ ಸಂಸ್ಥೆ ನಿರಪರಾಧಿತ್ವ ಸಾಬೀತುಪಡಿಸಲು ಹಣ ಕೇಳುವುದಿಲ್ಲ.",
    },
    "remote_app": {
        "en": "Next, they'll likely ask you to install an app like AnyDesk or share your screen. That hands them control of your phone and your bank apps.",
        "hi": "अगला कदम: वे AnyDesk जैसा ऐप इंस्टॉल करने या स्क्रीन शेयर करने को कहेंगे। इससे आपका फोन और बैंक ऐप उनके हाथ में चले जाते हैं।",
        "kn": "ಮುಂದೆ ಅವರು AnyDesk ನಂತಹ ಆ್ಯಪ್ ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಲು ಅಥವಾ ಸ್ಕ್ರೀನ್ ಹಂಚಲು ಹೇಳಬಹುದು. ಇದರಿಂದ ನಿಮ್ಮ ಫೋನ್ ಮತ್ತು ಬ್ಯಾಂಕ್ ಆ್ಯಪ್‌ಗಳು ಅವರ ಕೈಗೆ ಹೋಗುತ್ತವೆ.",
    },
    "otp": {
        "en": "Next, they'll likely ask for an OTP. Anyone who has your OTP can take money from your account.",
        "hi": "अगला कदम: वे ओटीपी मांगेंगे। जिसके पास आपका ओटीपी है, वह आपके खाते से पैसे निकाल सकता है।",
        "kn": "ಮುಂದೆ ಅವರು ಒಟಿಪಿ ಕೇಳಬಹುದು. ನಿಮ್ಮ ಒಟಿಪಿ ಇದ್ದವರು ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಹಣ ತೆಗೆಯಬಹುದು.",
    },
    "handoff": {
        "en": "Next, they'll likely pass you to a 'senior officer' to make it feel official. The second voice is part of the same group.",
        "hi": "अगला कदम: मामला असली लगे, इसलिए वे आपको किसी 'बड़े अधिकारी' से बात करवाएंगे। दूसरी आवाज़ भी उसी गिरोह की होती है।",
        "kn": "ಮುಂದೆ ನಂಬಿಕೆ ಹುಟ್ಟಿಸಲು ಅವರು ನಿಮ್ಮನ್ನು 'ಹಿರಿಯ ಅಧಿಕಾರಿ'ಗೆ ವರ್ಗಾಯಿಸಬಹುದು. ಆ ಎರಡನೇ ಧ್ವನಿಯೂ ಅದೇ ಗುಂಪಿನದು.",
    },
    "isolation": {
        "en": "Next, they'll likely tell you not to tell anyone and not to hang up. That's to stop you checking with your family.",
        "hi": "अगला कदम: वे कहेंगे कि किसी को न बताएं और फोन न काटें, ताकि आप परिवार से पूछ न सकें।",
        "kn": "ಮುಂದೆ ಅವರು ಯಾರಿಗೂ ಹೇಳಬೇಡಿ, ಕರೆ ಕಟ್ ಮಾಡಬೇಡಿ ಎನ್ನಬಹುದು. ನೀವು ಮನೆಯವರನ್ನು ಕೇಳದಂತೆ ತಡೆಯಲು ಹೀಗೆ ಮಾಡುತ್ತಾರೆ.",
    },
    "personal_info": {
        "en": "Next, they'll likely ask for your Aadhaar, PAN or bank details 'for verification'.",
        "hi": "अगला कदम: वे 'जांच' के नाम पर आपका आधार, पैन या बैंक विवरण मांगेंगे।",
        "kn": "ಮುಂದೆ ಅವರು 'ಪರಿಶೀಲನೆ'ಗಾಗಿ ನಿಮ್ಮ ಆಧಾರ್, ಪ್ಯಾನ್ ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರ ಕೇಳಬಹುದು.",
    },
    "threat": {
        "en": "Next, they'll likely threaten arrest, a case or a cut-off to rush you.",
        "hi": "अगला कदम: वे जल्दबाज़ी कराने के लिए गिरफ्तारी, केस या कनेक्शन काटने की धमकी देंगे।",
        "kn": "ಮುಂದೆ ನಿಮ್ಮನ್ನು ಅವಸರಪಡಿಸಲು ಬಂಧನ, ಕೇಸ್ ಅಥವಾ ಸಂಪರ್ಕ ಕಡಿತದ ಬೆದರಿಕೆ ಹಾಕಬಹುದು.",
    },
    "urgency": {
        "en": "Next, they'll likely give you a very short deadline so you don't stop to think.",
        "hi": "अगला कदम: वे बहुत कम समय देंगे ताकि आप सोच न सकें।",
        "kn": "ಮುಂದೆ ನೀವು ಯೋಚಿಸದಂತೆ ತುಂಬಾ ಕಡಿಮೆ ಸಮಯ ಕೊಡಬಹುದು.",
    },
}

T = {
    "match": {
        "en": "This matches a known scam script. You're at step {k} of {n}.",
        "hi": "यह एक जाने-पहचाने धोखाधड़ी के तरीके से मेल खाता है। आप {n} में से {k}वें कदम पर हैं।",
        "kn": "ಇದು ಗೊತ್ತಿರುವ ವಂಚನೆಯ ಮಾದರಿಗೆ ಹೊಂದುತ್ತದೆ. ನೀವು {n} ಹಂತಗಳಲ್ಲಿ {k}ನೇ ಹಂತದಲ್ಲಿದ್ದೀರಿ.",
    },
    "reports": {
        "en": "People reported this script {r} today.",
        "hi": "आज लोगों ने इस तरीके की {r} बार शिकायत की है।",
        "kn": "ಇಂದು ಜನರು ಈ ಮಾದರಿಯನ್ನು {r} ಬಾರಿ ವರದಿ ಮಾಡಿದ್ದಾರೆ.",
    },
    "other_lang": {
        "en": "Someone reported the same script in {lang} earlier today.",
        "hi": "आज पहले किसी ने यही तरीका {lang} में बताया था।",
        "kn": "ಇಂದು ಮೊದಲು ಯಾರೋ ಇದೇ ಮಾದರಿಯನ್ನು {lang}ನಲ್ಲಿ ವರದಿ ಮಾಡಿದ್ದರು.",
    },
    "nomatch_high": {
        "en": "This has clear warning signs of a scam, though it doesn't match a script I know yet.",
        "hi": "इसमें धोखाधड़ी के साफ संकेत हैं, हालांकि यह अभी किसी जाने-पहचाने तरीके से मेल नहीं खाता।",
        "kn": "ಇದರಲ್ಲಿ ವಂಚನೆಯ ಸ್ಪಷ್ಟ ಲಕ್ಷಣಗಳಿವೆ, ಆದರೆ ಇದು ಇನ್ನೂ ಗೊತ್ತಿರುವ ಯಾವುದೇ ಮಾದರಿಗೆ ಹೊಂದುತ್ತಿಲ್ಲ.",
    },
    "caution": {
        "en": "Some parts of this call are common in scams. Check before you share anything.",
        "hi": "इस कॉल की कुछ बातें धोखाधड़ी में आम हैं। कुछ भी बताने से पहले जांच लें।",
        "kn": "ಈ ಕರೆಯ ಕೆಲವು ಅಂಶಗಳು ವಂಚನೆಗಳಲ್ಲಿ ಸಾಮಾನ್ಯ. ಏನನ್ನೂ ಹಂಚುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.",
    },
    "low": {
        "en": "I didn't hear the usual signs of a scam. If something still feels off, call the organisation back on the number from its official website.",
        "hi": "मुझे धोखाधड़ी के आम संकेत नहीं सुनाई दिए। फिर भी शक हो तो संस्था की आधिकारिक वेबसाइट वाले नंबर पर खुद कॉल करें।",
        "kn": "ವಂಚನೆಯ ಸಾಮಾನ್ಯ ಲಕ್ಷಣಗಳು ಕೇಳಿಸಲಿಲ್ಲ. ಆದರೂ ಅನುಮಾನವಿದ್ದರೆ, ಸಂಸ್ಥೆಯ ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿರುವ ಸಂಖ್ಯೆಗೆ ನೀವೇ ಕರೆ ಮಾಡಿ.",
    },
    "act_high": {
        "en": "Don't send money, share an OTP or install anything. Hang up, and call the organisation yourself on its official number.",
        "hi": "पैसे न भेजें, ओटीपी न बताएं और कोई ऐप इंस्टॉल न करें। फोन काटें और संस्था के आधिकारिक नंबर पर खुद कॉल करें।",
        "kn": "ಹಣ ಕಳುಹಿಸಬೇಡಿ, ಒಟಿಪಿ ಹೇಳಬೇಡಿ, ಯಾವುದೇ ಆ್ಯಪ್ ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಬೇಡಿ. ಕರೆ ಕಟ್ ಮಾಡಿ, ಸಂಸ್ಥೆಯ ಅಧಿಕೃತ ಸಂಖ್ಯೆಗೆ ನೀವೇ ಕರೆ ಮಾಡಿ.",
    },
    "callback": {
        "en": "When they call back, you don't have to pick up.",
        "hi": "जब वे दोबारा कॉल करें, तो आपको फोन उठाने की ज़रूरत नहीं है।",
        "kn": "ಅವರು ಮತ್ತೆ ಕರೆ ಮಾಡಿದಾಗ ನೀವು ಕರೆ ಸ್ವೀಕರಿಸಬೇಕಾಗಿಲ್ಲ.",
    },
    "paid": {
        "en": "You've already sent money, so call 1930 right now. The sooner the bank is told, the better the chance of stopping it.",
        "hi": "आप पैसे भेज चुके हैं, इसलिए अभी 1930 पर कॉल करें। बैंक को जितनी जल्दी पता चले, पैसे रुकने की उतनी संभावना है।",
        "kn": "ನೀವು ಈಗಾಗಲೇ ಹಣ ಕಳುಹಿಸಿದ್ದೀರಿ, ಹಾಗಾಗಿ ಈಗಲೇ 1930ಗೆ ಕರೆ ಮಾಡಿ. ಬ್ಯಾಂಕ್‌ಗೆ ಬೇಗ ತಿಳಿದಷ್ಟೂ ಹಣ ತಡೆಯುವ ಸಾಧ್ಯತೆ ಹೆಚ್ಚು.",
    },
}


def _t(key: str, lg: str, **kw) -> str:
    return T[key].get(lg, T[key]["en"]).format(**kw)


def build(lang: str, risk: str, match: dict | None, extracted: dict) -> dict:
    lines = []
    prediction = None
    if extracted["already_paid"]:
        lines.append(_t("paid", lang))
    if match:
        lines.append(_t("match", lang, k=match["position"], n=match["total"]))
        if match["reports_today"]:
            r = match["reports_today"]
            lines.append(_t("reports", lang, r=("once" if r == 1 else f"{r} times") if lang == "en" else r))
        other = [l for l in match["languages"] if l != lang]
        if other and match["first_report"] and time.time() - match["first_report"]["created_at"] < 86400:
            lines.append(_t("other_lang", lang, lang=LANG_NAMES[other[0]][lang]))
        nxt = next((s for s in match["steps"] if s["state"] == "next"), None)
        if nxt:
            prediction = {"type": nxt["type"], "text": NEXT.get(nxt["type"], {}).get(lang)
                          or f"{label(nxt['type'], lang)}."}
            lines.append(prediction["text"])
    elif risk == "high":
        lines.append(_t("nomatch_high", lang))
    elif risk == "caution":
        lines.append(_t("caution", lang))
    else:
        lines.append(_t("low", lang))
    if risk in ("high", "caution") or match:
        lines.append(_t("act_high", lang))
        if "callback" in extracted["sequence"]:
            lines.append(_t("callback", lang))
    here = next((s["type"] for s in match["steps"] if s["state"] == "here"), None) if match else (
        extracted["sequence"][-1] if extracted["sequence"] else None)
    if here == "callback" and len(extracted["sequence"]) > 1:
        here = extracted["sequence"][-2]
    say = {"type": here, "text": counter(here, lang)} if here and counter(here, lang) else None
    return {"lines": lines, "prediction": prediction, "speech": " ".join(lines), "say": say}


# What to say back at each step: a question or line the script can't survive.
COUNTER = {
    "authority": {
        "en": "Ask: \"What's your name, badge number and police station? I'll call the station back myself.\" Real officers are fine with this. Scammers stall or get angry.",
        "hi": "पूछिए: \"आपका नाम, बैज नंबर और थाना क्या है? मैं थाने पर खुद कॉल करूँगा।\" असली अधिकारी इसका बुरा नहीं मानते, ठग टालते हैं या भड़क जाते हैं।",
        "kn": "ಕೇಳಿ: \"ನಿಮ್ಮ ಹೆಸರು, ಬ್ಯಾಡ್ಜ್ ಸಂಖ್ಯೆ ಮತ್ತು ಠಾಣೆ ಯಾವುದು? ನಾನೇ ಠಾಣೆಗೆ ಕರೆ ಮಾಡುತ್ತೇನೆ.\" ನಿಜವಾದ ಅಧಿಕಾರಿಗಳು ಒಪ್ಪುತ್ತಾರೆ, ವಂಚಕರು ತಪ್ಪಿಸಿಕೊಳ್ಳುತ್ತಾರೆ.",
    },
    "lure": {
        "en": "Say: \"Then deduct any fee from the prize.\" A real prize never needs you to pay first.",
        "hi": "कहिए: \"फीस इनाम में से काट लीजिए।\" असली इनाम के लिए पहले पैसे नहीं देने पड़ते।",
        "kn": "ಹೇಳಿ: \"ಶುಲ್ಕವನ್ನು ಬಹುಮಾನದಿಂದಲೇ ಕಡಿತ ಮಾಡಿ.\" ನಿಜವಾದ ಬಹುಮಾನಕ್ಕೆ ಮೊದಲು ಹಣ ಕೊಡಬೇಕಿಲ್ಲ.",
    },
    "problem": {
        "en": "Say: \"Send the notice in writing. I'll take it to my local police station.\"",
        "hi": "कहिए: \"नोटिस लिखित में भेजिए, मैं उसे लेकर अपने थाने जाऊँगा।\"",
        "kn": "ಹೇಳಿ: \"ನೋಟಿಸ್ ಅನ್ನು ಬರಹದಲ್ಲಿ ಕಳುಹಿಸಿ, ನಾನು ನನ್ನ ಠಾಣೆಗೆ ತೆಗೆದುಕೊಂಡು ಹೋಗುತ್ತೇನೆ.\"",
    },
    "threat": {
        "en": "Say: \"Then send the officers to my house. I'll wait.\" Then hang up. Arrests don't happen over the phone.",
        "hi": "कहिए: \"तो अधिकारियों को घर भेज दीजिए, मैं इंतज़ार करूँगा।\" फिर फोन काट दीजिए। फोन पर गिरफ्तारी नहीं होती।",
        "kn": "ಹೇಳಿ: \"ಹಾಗಾದರೆ ಅಧಿಕಾರಿಗಳನ್ನು ಮನೆಗೆ ಕಳುಹಿಸಿ, ನಾನು ಕಾಯುತ್ತೇನೆ.\" ನಂತರ ಕರೆ ಕಟ್ ಮಾಡಿ. ಫೋನ್‌ನಲ್ಲಿ ಬಂಧನ ಆಗುವುದಿಲ್ಲ.",
    },
    "handoff": {
        "en": "Say: \"I'll speak to your senior at the police station, in person.\"",
        "hi": "कहिए: \"आपके सीनियर से मैं थाने जाकर मिलूँगा।\"",
        "kn": "ಹೇಳಿ: \"ನಿಮ್ಮ ಹಿರಿಯರನ್ನು ನಾನು ಠಾಣೆಯಲ್ಲೇ ಭೇಟಿಯಾಗುತ್ತೇನೆ.\"",
    },
    "isolation": {
        "en": "Say: \"I'm putting my son on the line.\" A real investigation never needs you to hide it from family.",
        "hi": "कहिए: \"मैं अपने बेटे को फोन देता हूँ।\" असली जांच में परिवार से छिपाने की ज़रूरत नहीं होती।",
        "kn": "ಹೇಳಿ: \"ನನ್ನ ಮಗನಿಗೆ ಫೋನ್ ಕೊಡುತ್ತೇನೆ.\" ನಿಜವಾದ ತನಿಖೆಯಲ್ಲಿ ಮನೆಯವರಿಂದ ಮುಚ್ಚಿಡುವ ಅಗತ್ಯವಿಲ್ಲ.",
    },
    "video": {
        "en": "Say no and hang up. No police force questions anyone on a video call.",
        "hi": "मना कीजिए और फोन काटिए। कोई पुलिस वीडियो कॉल पर पूछताछ नहीं करती।",
        "kn": "ಬೇಡ ಎಂದು ಕರೆ ಕಟ್ ಮಾಡಿ. ಯಾವ ಪೊಲೀಸರೂ ವಿಡಿಯೋ ಕರೆಯಲ್ಲಿ ವಿಚಾರಣೆ ಮಾಡುವುದಿಲ್ಲ.",
    },
    "urgency": {
        "en": "Say: \"I need time. Call me tomorrow.\" Real cases don't expire in thirty minutes.",
        "hi": "कहिए: \"मुझे समय चाहिए, कल फोन कीजिए।\" असली केस तीस मिनट में खत्म नहीं होते।",
        "kn": "ಹೇಳಿ: \"ನನಗೆ ಸಮಯ ಬೇಕು, ನಾಳೆ ಕರೆ ಮಾಡಿ.\" ನಿಜವಾದ ಕೇಸ್‌ಗಳು ಮೂವತ್ತು ನಿಮಿಷದಲ್ಲಿ ಮುಗಿಯುವುದಿಲ್ಲ.",
    },
    "personal_info": {
        "en": "Don't share it. Say: \"You already have my details if you're really the police.\"",
        "hi": "मत बताइए। कहिए: \"अगर आप सच में पुलिस हैं तो मेरी जानकारी आपके पास पहले से है।\"",
        "kn": "ಹೇಳಬೇಡಿ. ಹೇಳಿ: \"ನೀವು ನಿಜವಾಗಿ ಪೊಲೀಸರಾದರೆ ನನ್ನ ವಿವರ ನಿಮ್ಮ ಬಳಿ ಈಗಾಗಲೇ ಇದೆ.\"",
    },
    "remote_app": {
        "en": "Don't install anything. Hang up.",
        "hi": "कुछ भी इंस्टॉल मत कीजिए। फोन काट दीजिए।",
        "kn": "ಏನನ್ನೂ ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಬೇಡಿ. ಕರೆ ಕಟ್ ಮಾಡಿ.",
    },
    "otp": {
        "en": "Never read out an OTP. Hang up.",
        "hi": "ओटीपी कभी मत बताइए। फोन काट दीजिए।",
        "kn": "ಒಟಿಪಿ ಯಾವತ್ತೂ ಹೇಳಬೇಡಿ. ಕರೆ ಕಟ್ ಮಾಡಿ.",
    },
    "payment": {
        "en": "Say: \"I'll pay only at the court or the police station, against a receipt.\" Then hang up.",
        "hi": "कहिए: \"मैं पैसे सिर्फ कोर्ट या थाने में रसीद लेकर दूँगा।\" फिर फोन काट दीजिए।",
        "kn": "ಹೇಳಿ: \"ನಾನು ಕೋರ್ಟ್ ಅಥವಾ ಠಾಣೆಯಲ್ಲೇ ರಸೀದಿ ಪಡೆದು ಹಣ ಕೊಡುತ್ತೇನೆ.\" ನಂತರ ಕರೆ ಕಟ್ ಮಾಡಿ.",
    },
}


def counter(step: str, lang: str) -> str | None:
    c = COUNTER.get(step)
    return (c.get(lang) or c["en"]) if c else None
