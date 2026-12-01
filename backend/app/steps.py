"""The language-independent steps a scam call is made of.

A call in Hindi, Kannada or English is reduced to an ordered list of these step
codes. Matching works on the codes, so the language of the call never matters.
"""

LANGS = ("en", "hi", "kn")

LANG_NAMES = {
    "en": {"en": "English", "hi": "अंग्रेज़ी", "kn": "ಇಂಗ್ಲಿಷ್"},
    "hi": {"en": "Hindi", "hi": "हिंदी", "kn": "ಹಿಂದಿ"},
    "kn": {"en": "Kannada", "hi": "कन्नड़", "kn": "ಕನ್ನಡ"},
}

# weight: how much a step says about the call being a scam (used for matching and risk)
STEPS = {
    "authority": {
        "weight": 1.0,
        "label": {
            "en": "Claims to be an official",
            "hi": "खुद को अधिकारी बताता है",
            "kn": "ತಾನು ಅಧಿಕಾರಿ ಎಂದು ಹೇಳಿಕೊಳ್ಳುತ್ತಾನೆ",
        },
    },
    "lure": {
        "weight": 1.0,
        "label": {
            "en": "Offers a prize, refund or reward",
            "hi": "इनाम, रिफंड या कैशबैक का लालच देता है",
            "kn": "ಬಹುಮಾನ, ರಿಫಂಡ್ ಅಥವಾ ಕ್ಯಾಶ್‌ಬ್ಯಾಕ್ ಆಮಿಷ ಒಡ್ಡುತ್ತಾನೆ",
        },
    },
    "problem": {
        "weight": 1.0,
        "label": {
            "en": "Says you're linked to a crime or a problem",
            "hi": "कहता है कि आप किसी अपराध या समस्या में फंसे हैं",
            "kn": "ನೀವು ಅಪರಾಧ ಅಥವಾ ಸಮಸ್ಯೆಯಲ್ಲಿ ಸಿಲುಕಿದ್ದೀರಿ ಎನ್ನುತ್ತಾನೆ",
        },
    },
    "threat": {
        "weight": 1.2,
        "label": {
            "en": "Threatens arrest, a case or a cut-off",
            "hi": "गिरफ्तारी, केस या कनेक्शन कटने की धमकी देता है",
            "kn": "ಬಂಧನ, ಕೇಸ್ ಅಥವಾ ಸಂಪರ್ಕ ಕಡಿತದ ಬೆದರಿಕೆ ಹಾಕುತ್ತಾನೆ",
        },
    },
    "handoff": {
        "weight": 1.0,
        "label": {
            "en": "Passes you to a 'senior officer'",
            "hi": "किसी 'बड़े अधिकारी' से बात करवाता है",
            "kn": "'ಹಿರಿಯ ಅಧಿಕಾರಿ'ಗೆ ಕರೆ ವರ್ಗಾಯಿಸುತ್ತಾನೆ",
        },
    },
    "isolation": {
        "weight": 1.5,
        "label": {
            "en": "Tells you to keep it secret and stay on the line",
            "hi": "किसी को न बताने और फोन न काटने को कहता है",
            "kn": "ಯಾರಿಗೂ ಹೇಳಬೇಡಿ, ಕರೆ ಕಟ್ ಮಾಡಬೇಡಿ ಎನ್ನುತ್ತಾನೆ",
        },
    },
    "video": {
        "weight": 2.0,
        "label": {
            "en": "Moves you to a video call and keeps you on camera",
            "hi": "वीडियो कॉल पर ले जाकर कैमरे के सामने रखता है",
            "kn": "ವಿಡಿಯೋ ಕರೆಗೆ ಕರೆದು ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಇರಿಸುತ್ತಾನೆ",
        },
    },
    "urgency": {
        "weight": 0.5,
        "label": {
            "en": "Gives you a very short deadline",
            "hi": "बहुत कम समय देता है",
            "kn": "ತುಂಬಾ ಕಡಿಮೆ ಸಮಯ ಕೊಡುತ್ತಾನೆ",
        },
    },
    "personal_info": {
        "weight": 1.0,
        "label": {
            "en": "Asks for Aadhaar, PAN or bank details",
            "hi": "आधार, पैन या बैंक की जानकारी मांगता है",
            "kn": "ಆಧಾರ್, ಪ್ಯಾನ್ ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರ ಕೇಳುತ್ತಾನೆ",
        },
    },
    "remote_app": {
        "weight": 1.5,
        "label": {
            "en": "Asks you to install an app or share your screen",
            "hi": "कोई ऐप इंस्टॉल करने या स्क्रीन शेयर करने को कहता है",
            "kn": "ಆ್ಯಪ್ ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಲು ಅಥವಾ ಸ್ಕ್ರೀನ್ ಹಂಚಲು ಹೇಳುತ್ತಾನೆ",
        },
    },
    "otp": {
        "weight": 1.5,
        "label": {
            "en": "Asks for an OTP or PIN",
            "hi": "ओटीपी या पिन मांगता है",
            "kn": "ಒಟಿಪಿ ಅಥವಾ ಪಿನ್ ಕೇಳುತ್ತಾನೆ",
        },
    },
    "payment": {
        "weight": 1.5,
        "label": {
            "en": "Demands money to 'verify' you or settle it",
            "hi": "'जांच' या मामला निपटाने के लिए पैसे मांगता है",
            "kn": "'ಪರಿಶೀಲನೆ'ಗಾಗಿ ಅಥವಾ ಪ್ರಕರಣ ಮುಗಿಸಲು ಹಣ ಕೇಳುತ್ತಾನೆ",
        },
    },
    "callback": {
        "weight": 0.3,
        "label": {
            "en": "Says they'll call back",
            "hi": "कहता है कि दोबारा कॉल करेगा",
            "kn": "ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇನೆ ಎನ್ನುತ್ತಾನೆ",
        },
    },
}

# Steps whose presence alone is a strong warning sign.
RED_FLAGS = {"video", "remote_app", "otp", "isolation"}


def label(step: str, lang: str) -> str:
    return STEPS[step]["label"].get(lang) or STEPS[step]["label"]["en"]


def weight(step: str) -> float:
    return STEPS[step]["weight"]
