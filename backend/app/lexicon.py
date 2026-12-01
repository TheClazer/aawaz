"""Phrase patterns for each step, in English, romanised Hindi (Hinglish),
Devanagari Hindi and Kannada.

People retell a call in reported speech ("he said he's from customs",
"usne kaha police aayegi"), so patterns cover both the scammer's words and
the way a victim describes them. Latin patterns use word boundaries; Indic
patterns are plain substrings because \\b is unreliable with combining marks.
"""

LATIN = {
    "authority": [
        r"police", r"pulis", r"cyber ?(cell|crime|police)", r"crime branch", r"\bcbi\b",
        r"customs?", r"narcotics?", r"\bncb\b", r"enforcement directorate", r"\bed (office|officer|department)",
        r"income ?tax", r"\btrai\b", r"telecom (department|authority|regulatory)", r"\bdot\b",
        r"fed ?ex", r"\bdhl\b", r"blue ?dart", r"courier", r"\brbi\b", r"reserve bank",
        r"(from|calling from|call from) (the )?(sbi|hdfc|icici|axis|kotak|pnb|bank)",
        r"(sbi|hdfc|icici|axis|kotak|bank) (se|ki taraf se|customer care|manager|officer)",
        r"electricity (board|department|office)", r"\bbescom\b", r"bijli (vibhag|office|department)",
        r"inspector", r"\bdcp\b", r"\bsho\b", r"officer", r"adhikari", r"afsar", r"thane? se",
        r"government (official|department)", r"sarkari",
        r"social security administration", r"federal trade commission", r"\bftc\b", r"\birs\b", r"internal revenue",
        r"(amazon|microsoft|apple|paypal) (refund|customer service|customer support|support|security|technical|tech)",
        r"(refund|customer service|support|security|technical support|tech support) (department |team )?(of|at|from) (amazon|microsoft|apple|paypal)",
        r"(from|calling from|with) (the )?(microsoft|apple|paypal)\b",
    ],
    "lure": [
        r"lottery", r"won (a|the)? ?(prize|lottery|car|reward)", r"\bprize\b", r"cash ?back",
        r"\brefund\b", r"\breward\b", r"inaam", r"lucky draw", r"kbc",
    ],
    "problem": [
        r"drugs?", r"\bmdma\b", r"illegal", r"contraband", r"(fake|forged) passports?",
        r"money laundering", r"laundering", r"(case|fir|complaint) (is |has been )?(registered|filed|lodged|darj)",
        r"case darj", r"aadhaar (card |number )?(is |was |has been )?(misused|linked|used)",
        r"(your|aapke|apke) (name|naam) (pe|par|se|on)", r"in your name",
        r"(number|sim) (is |was )?(being )?used (for|in)", r"kyc (is |has )?(expired|pending|not updated|update|band)",
        r"(account|khata) (is |will be |has been )?(blocked|suspended|frozen|band)",
        r"sim (is |will be )?(blocked|deactivated|band)", r"bill (is )?(unpaid|pending|due|baki|bakaya)",
        r"suspicious (transaction|activity)", r"involved in", r"gair ?kanooni", r"parcel (mein|me|has|had|with|contains?)",
        r"your (computer|device|system|laptop|pc) (is |has been |was |got |might be |may be )?(infected|hacked|compromised)",
        r"(unauthori[sz]ed|fraudulent) (transaction|charge|purchase|activity|payment)s?",
    ],
    "threat": [
        r"arrest", r"giraft?aa?r", r"\bjail\b", r"warrant", r"legal action", r"(police|cops) (will|aayegi|ayegi|aa jayegi|will come)",
        r"\bcourt\b", r"prosecut", r"(will be |account will be )(frozen|seized|blocked)",
        r"(disconnect|cut off|cut)(ed)? (tonight|today|in)", r"(connection|bijli|light) (kat|cut)",
        r"kanooni karwai", r"case (karenge|hoga|lagega)", r"jail (bhej|ho)",
    ],
    "handoff": [
        r"(transfer|connect)(red|ed)? (the call |my call |me |you )?to (a |the )?(senior|officer|inspector|cbi|department|dcp|police)",
        r"senior (officer|inspector|se)", r"(officer|sahab|sir) se baat", r"baat karwa", r"line transfer",
        r"another officer", r"(his|their) (senior|boss)",
    ],
    "isolation": [
        r"(don'?t|do not|not to|never) (tell|inform|share (this|it) with) (anyone|anybody|your family|family|anyone else)",
        r"keep (it|this) (a )?(secret|confidential)", r"\bconfidential\b", r"\bsecret\b",
        r"(don'?t|do not|not to) (disconnect|cut|hang up|end)( the call)?", r"stay on (the )?(line|call)",
        r"(don'?t|do not|not to) talk to anyone", r"alone in (a|your|the) room", r"lock (the|your) (door|room)",
        r"kisi ko (mat|na|nahi|nahin) bata", r"(phone|call) (mat|na) kaat", r"gupt",
    ],
    "video": [
        r"video ?call", r"\bskype\b", r"whats ?app video", r"on (the )?camera", r"camera (on|chalu)",
        r"digital(ly)? arrest", r"video (pe|par) (raho|rahiye|aao)",
    ],
    "urgency": [
        r"immediately", r"right now", r"\burgent(ly)?\b", r"within \d+ ?(minutes?|mins?|hours?|hrs?)",
        r"in (the next )?\d+ ?(minutes?|mins?|hours?|hrs?)", r"today itself", r"\basap\b", r"last chance",
        r"\bturant\b", r"\bjaldi\b", r"aaj hi", r"\d+ ?(ghante|minute|min) (mein|me|ke andar)", r"before (tonight|evening|\d)",
    ],
    "personal_info": [
        r"(asked|asking|wanted|needs?|give|tell|share|send|verify)( me)? (for )?(my |your |the )?(aadhaar|aadhar|pan|account|bank|card|debit card|credit card) (number|details|no|card)",
        r"(aadhaar|aadhar|pan|account|card) (number|details)( bhi)? (batao|bataiye|maanga|manga|do|dijiye|bhejo|share kar)",
        r"\bcvv\b", r"bank details",
        r"(give|tell|provide|confirm|verify|read|need|have|get|ask(ed|ing)? (you )?for)( me| us)? (with )?(your )?(full )?(social security|ssn)( number)?",
        r"(give|tell|provide|confirm|verify|read|need|have|get)( me| us)? (with )?your (government |national )?(id|identification) (number|card)",
        r"(give|tell|provide|confirm|verify|read|need|have|get|ask(ed|ing)? (you )?for)( me| us)? (with )?(your |the )?(bank )?(account|routing) number",
    ],
    "remote_app": [
        r"any ?desk", r"team ?viewer", r"quick ?support", r"rust ?desk", r"screen ?shar(e|ing)",
        r"(install|download)(ed)? (an |this |the |one )?(app|apk|application)", r"\bapk\b",
        r"app (download|install)", r"link (pe|par) click", r"click (on )?(the|a|this) link",
        r"(give|allow|let|grant|asked for|wanted)( me| him| them| us)? (remote|remotely)( access| control)?",
        r"remote (desktop|control|access) (app|software|tool|session)",
        r"(give|allow|let|grant)( me| him| them| us)? access (to )?your (computer|device|system|laptop|pc|screen|phone)",
        r"download(ing|ed)? (this|the|a|our|some|an|that)( \w+)? (software|tool|program|application|app)",
    ],
    "otp": [
        r"\botp\b", r"one ?time password", r"verification code", r"\bupi pin\b", r"\batm pin\b",
        r"(tell|share|give|read)( me)? (the |your )?(code|pin)", r"code (batao|bataiye|bhejo)",
    ],
    "payment": [
        r"transfer(red)? (the |some |all )?(money|amount|funds|rs|₹|\d)", r"(send|pay|deposit)(ing)? (the |some )?(money|amount|rs|₹|\d|fine|penalty)",
        r"security (amount|deposit)", r"verification (amount|fee|charge)", r"refundable", r"safe (account|custody)",
        r"(rbi|government|secret|supervision) account", r"\bfine\b", r"\bpenalty\b", r"processing fee",
        r"paise? (bhej|transfer|jama|de)", r"(rupaye|rupees?|rs\.?|₹) ?[\d,]* ?(bhej|transfer|jama|pay|de)",
        r"jama kar", r"(asked|demanded|wanted) (me )?(to pay|money|for money|rs|₹)",
        r"(buy|pay|purchase|send)[^.]{0,25}gift ?cards?[^.]{0,40}(code|number|pin|scratch|read|photo|send)",
        r"(pay|payment)[^.]{0,15}(in|with|via|through) gift ?cards?",
    ],
    "callback": [
        r"call (you |me )?(back|again)", r"(will|would) call( you| me)? (back|again|later|in)", r"call back",
        r"(dobara|wapas|vapas|fir se|phir se) (call|phone)", r"call kar(enge|ega|ungi|unga)",
    ],
}

INDIC = {
    "authority": [
        "पुलिस", "सीबीआई", "सीबीआइ", "कस्टम", "कूरियर", "कुरियर", "अधिकारी", "अफसर", "अफ़सर", "इंस्पेक्टर",
        "साइबर", "क्राइम ब्रांच", "नारकोटिक्स", "आयकर", "इनकम टैक्स", "ट्राई", "बिजली विभाग", "बिजली दफ्तर",
        "थाने से", "बैंक से", "बैंक की तरफ से", "सरकारी",
        "ಪೊಲೀಸ್", "ಸಿಬಿಐ", "ಕಸ್ಟಮ್ಸ್", "ಕಸ್ಟಮ್", "ಕೊರಿಯರ್", "ಅಧಿಕಾರಿ", "ಇನ್ಸ್‌ಪೆಕ್ಟರ್", "ಇನ್ಸ್ಪೆಕ್ಟರ್", "ಸೈಬರ್",
        "ಕ್ರೈಂ ಬ್ರಾಂಚ್", "ನಾರ್ಕೋಟಿಕ್ಸ್", "ಆದಾಯ ತೆರಿಗೆ", "ಟ್ರಾಯ್", "ವಿದ್ಯುತ್ ಇಲಾಖೆ", "ಬೆಸ್ಕಾಂ", "ಬ್ಯಾಂಕ್‌ನಿಂದ", "ಬ್ಯಾಂಕಿನಿಂದ", "ಸರ್ಕಾರಿ",
    ],
    "lure": [
        "लॉटरी", "इनाम", "रिफंड", "कैशबैक", "लकी ड्रॉ",
        "ಲಾಟರಿ", "ಬಹುಮಾನ", "ರಿಫಂಡ್", "ಕ್ಯಾಶ್‌ಬ್ಯಾಕ್", "ಲಕ್ಕಿ ಡ್ರಾ",
    ],
    "problem": [
        "ड्रग्स", "ड्रग", "नशीले", "अवैध", "गैरकानूनी", "गैर-कानूनी", "मनी लॉन्ड्रिंग", "केस दर्ज", "एफआईआर",
        "आपके नाम पर", "आपके नाम से", "आधार का गलत", "आधार कार्ड का गलत", "केवाईसी", "खाता बंद", "अकाउंट बंद",
        "सिम बंद", "बिल बकाया", "बिल नहीं भरा", "पार्सल में",
        "ಡ್ರಗ್ಸ್", "ಮಾದಕ", "ಅಕ್ರಮ", "ಕಾನೂನುಬಾಹಿರ", "ಮನಿ ಲಾಂಡರಿಂಗ್", "ಕೇಸ್ ದಾಖಲ", "ಎಫ್ಐಆರ್", "ಎಫ್‌ಐಆರ್",
        "ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ", "ನಿಮ್ಮ ಹೆಸರಲ್ಲಿ", "ಆಧಾರ್ ದುರುಪಯೋಗ", "ಕೆವೈಸಿ", "ಖಾತೆ ಬ್ಲಾಕ್", "ಅಕೌಂಟ್ ಬ್ಲಾಕ್",
        "ಸಿಮ್ ಬ್ಲಾಕ್", "ಬಿಲ್ ಬಾಕಿ", "ಪಾರ್ಸೆಲ್‌ನಲ್ಲಿ", "ಪಾರ್ಸೆಲ್ನಲ್ಲಿ",
    ],
    "threat": [
        "गिरफ्तार", "गिरफ़्तार", "अरेस्ट", "जेल", "वारंट", "कानूनी कार्रवाई", "पुलिस आएगी", "पुलिस घर", "कोर्ट",
        "कनेक्शन कट", "बिजली कट", "बिजली काट",
        "ಬಂಧನ", "ಬಂಧಿಸ", "ಅರೆಸ್ಟ್", "ಜೈಲು", "ವಾರಂಟ್", "ಕಾನೂನು ಕ್ರಮ", "ಕೋರ್ಟ್", "ಸಂಪರ್ಕ ಕಡಿತ", "ವಿದ್ಯುತ್ ಕಡಿತ",
        "ಪೊಲೀಸರು ಬರುತ್ತಾರೆ", "ಪೊಲೀಸ್ ಬರುತ್ತಾರೆ",
    ],
    "handoff": [
        "ट्रांसफर कर दिया", "कॉल ट्रांसफर", "सीनियर", "बड़े अधिकारी", "बड़े अफसर", "अफसर से बात", "अधिकारी से बात",
        "ಕರೆ ವರ್ಗಾಯಿಸ", "ಕಾಲ್ ಟ್ರಾನ್ಸ್‌ಫರ್", "ಹಿರಿಯ ಅಧಿಕಾರಿ", "ಸೀನಿಯರ್", "ಮೇಲಧಿಕಾರಿ",
    ],
    "isolation": [
        "किसी को मत बता", "किसी को न बता", "किसी को नहीं बता", "किसी से बात मत", "गुप्त", "फोन मत काट", "फ़ोन मत काट",
        "कॉल मत काट", "कॉल न काट", "कमरे में अकेले", "परिवार को मत",
        "ಯಾರಿಗೂ ಹೇಳಬೇಡ", "ಯಾರಿಗೂ ಹೇಳಬಾರದು", "ಯಾರಿಗೂ ಹೇಳಬಾರದೆಂದು", "ರಹಸ್ಯ", "ಕರೆ ಕಟ್ ಮಾಡಬೇಡ", "ಕಾಲ್ ಕಟ್ ಮಾಡಬೇಡ",
        "ಫೋನ್ ಕಟ್ ಮಾಡಬೇಡ", "ಒಬ್ಬರೇ ಕೋಣೆ", "ಮನೆಯವರಿಗೆ ಹೇಳಬೇಡ",
    ],
    "video": [
        "वीडियो कॉल", "विडियो कॉल", "स्काइप", "कैमरा", "कैमरे", "डिजिटल अरेस्ट",
        "ವಿಡಿಯೋ ಕಾಲ್", "ವಿಡಿಯೋ ಕರೆ", "ವೀಡಿಯೊ ಕರೆ", "ವೀಡಿಯೋ ಕಾಲ್", "ಸ್ಕೈಪ್", "ಕ್ಯಾಮೆರಾ", "ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್",
    ],
    "urgency": [
        "तुरंत", "फौरन", "फ़ौरन", "आज ही", "घंटे में", "घंटे के अंदर", "मिनट में", "जल्दी",
        "ತಕ್ಷಣ", "ಈಗಲೇ", "ಇವತ್ತೇ", "ಇಂದೇ", "ಗಂಟೆಯೊಳಗೆ", "ನಿಮಿಷದಲ್ಲಿ", "ನಿಮಿಷದೊಳಗೆ", "ಬೇಗ",
    ],
    "personal_info": [
        "आधार नंबर", "आधार कार्ड नंबर", "पैन नंबर", "खाता नंबर", "अकाउंट नंबर", "बैंक की जानकारी", "बैंक डिटेल",
        "कार्ड नंबर",
        "ಆಧಾರ್ ಸಂಖ್ಯೆ", "ಆಧಾರ್ ನಂಬರ್", "ಪ್ಯಾನ್ ಸಂಖ್ಯೆ", "ಖಾತೆ ಸಂಖ್ಯೆ", "ಅಕೌಂಟ್ ನಂಬರ್", "ಬ್ಯಾಂಕ್ ವಿವರ", "ಕಾರ್ಡ್ ನಂಬರ್",
    ],
    "remote_app": [
        "एनीडेस्क", "ऐप डाउनलोड", "ऐप इंस्टॉल", "एप डाउनलोड", "स्क्रीन शेयर", "लिंक पर क्लिक",
        "ಎನಿಡೆಸ್ಕ್", "ಆ್ಯಪ್ ಡೌನ್‌ಲೋಡ್", "ಆಪ್ ಡೌನ್‌ಲೋಡ್", "ಆ್ಯಪ್ ಇನ್‌ಸ್ಟಾಲ್", "ಆಪ್ ಇನ್‌ಸ್ಟಾಲ್", "ಸ್ಕ್ರೀನ್ ಶೇರ್",
        "ಲಿಂಕ್ ಕ್ಲಿಕ್",
    ],
    "otp": [
        "ओटीपी", "पिन नंबर", "यूपीआई पिन",
        "ಒಟಿಪಿ", "ಓಟಿಪಿ", "ಪಿನ್ ನಂಬರ್", "ಯುಪಿಐ ಪಿನ್",
    ],
    "payment": [
        "पैसे भेज", "पैसे ट्रांसफर", "पैसे जमा", "रुपये भेज", "रुपये ट्रांसफर", "रुपये जमा", "रकम", "जुर्माना",
        "भुगतान", "पेमेंट", "सुरक्षा राशि", "पैसे मांगे", "पैसे मांग",
        "ಹಣ ಕಳುಹಿಸ", "ಹಣ ವರ್ಗಾಯಿಸ", "ಹಣ ಟ್ರಾನ್ಸ್‌ಫರ್", "ಹಣ ಹಾಕ", "ರೂಪಾಯಿ ಕಳುಹಿಸ", "ರೂಪಾಯಿ ಹಾಕ", "ದಂಡ", "ಪಾವತಿ",
        "ಠೇವಣಿ", "ಹಣ ಕೇಳ", "ಹಣ ಕೊಡ",
    ],
    "callback": [
        "वापस कॉल", "दोबारा कॉल", "फिर से कॉल", "कॉल करेंगे", "कॉल करेगा",
        "ಮತ್ತೆ ಕರೆ", "ಮತ್ತೆ ಕಾಲ್", "ವಾಪಸ್ ಕಾಲ್", "ಮರಳಿ ಕರೆ",
    ],
}

# The person saying they already sent money: changes the advice to "call 1930 now".
ALREADY_PAID = [
    r"\bi (have )?(already )?(paid|sent|transferred)\b", r"\bi (did )?(pay|send|transfer)(ed)? (him|them|the)",
    r"maine .{0,25}(bhej|transfer|de|jama) (diye|diya|kar diye|kar diya|kiye)",
    "मैंने .{0,25}(भेज|ट्रांसफर|जमा|दे) (दिए|दिया|कर दिए|कर दिया)",
    "ನಾನು .{0,25}(ಕಳುಹಿಸಿದೆ|ಹಾಕಿದೆ|ಪಾವತಿಸಿದೆ|ಕೊಟ್ಟೆ|ವರ್ಗಾಯಿಸಿದೆ)",
]

# Words that, right around a match, mean the opposite ("he didn't ask for an OTP",
# "the bank said never share your OTP"). Only applied to the steps listed below.
NEGATION_BEFORE = r"(didn'?t|did not|never|no one|nobody|not|don'?t|do not|kabhi( bhi)?|कभी|ಎಂದಿಗೂ|ಯಾವತ್ತೂ)\b[^.]{0,22}$"
NEGATION_AFTER = r"^[^.।]{0,14}(nahi|nahin|\bmat\b|नहीं|नही|ಇಲ್ಲ|ಿಲ್ಲ|ಕೇಳಲಿಲ್ಲ|ಹೇಳಬೇಡ|ಬೇಡ|मत)"
NEGATABLE = {"payment", "otp", "remote_app", "video", "personal_info"}

AGENCIES = [
    (r"social security administration", "Social Security Administration"),
    (r"federal trade commission|\bftc\b", "Federal Trade Commission"),
    (r"\birs\b|internal revenue", "IRS"),
    (r"microsoft (refund|customer|support|security|technical|tech)|(of|at|from) microsoft\b", "Microsoft (impersonated)"),
    (r"amazon (refund|customer|support|security)|(department|team) (of|at|from) amazon", "Amazon (impersonated)"),
    (r"cbi|सीबीआई|सीबीआइ|ಸಿಬಿಐ", "CBI"),
    (r"customs?|कस्टम|ಕಸ್ಟಮ್", "Customs"),
    (r"narcotics|\bncb\b|नारकोटिक्स|ಾರ್ಕೋಟಿಕ್ಸ್", "Narcotics bureau"),
    (r"enforcement directorate|\bed (office|officer)", "Enforcement Directorate"),
    (r"fed ?ex|\bdhl\b|blue ?dart|courier|कूरियर|कुरियर|ಕೊರಿಯರ್", "Courier company"),
    (r"\btrai\b|telecom|ट्राई|ಟ್ರಾಯ್", "Telecom regulator (TRAI)"),
    (r"\brbi\b|reserve bank", "RBI"),
    (r"income ?tax|आयकर|इनकम टैक्स|ಆದಾಯ ತೆರಿಗೆ", "Income Tax"),
    (r"electricity|bescom|bijli|बिजली|ವಿದ್ಯುತ್|ಬೆಸ್ಕಾಂ", "Electricity board"),
    (r"\b(sbi|hdfc|icici|axis|kotak|pnb)\b|\bbank\b|बैंक|ಬ್ಯಾಂಕ್", "Bank"),
    (r"police|pulis|cyber|crime branch|inspector|पुलिस|साइबर|इंस्पेक्टर|ಪೊಲೀಸ್|ಸೈಬರ್|ಇನ್ಸ್", "Police"),
]

APPS = [
    (r"any ?desk|एनीडेस्क|ಎನಿಡೆಸ್ಕ್", "AnyDesk"),
    (r"team ?viewer", "TeamViewer"),
    (r"quick ?support", "QuickSupport"),
    (r"skype|स्काइप|ಸ್ಕೈಪ್", "Skype"),
    (r"whats ?app|व्हाट्सएप|ವಾಟ್ಸಾಪ್", "WhatsApp"),
]
