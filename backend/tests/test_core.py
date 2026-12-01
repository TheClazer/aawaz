import os
import tempfile

os.environ["AAWAZ_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

import pytest  # noqa: E402

from app import matcher, report, store  # noqa: E402
from app.extract import extract  # noqa: E402
from app.main import analyze_text  # noqa: E402

HINDI = ("मुझे एक कॉल आया, उसने कहा कि वह FedEx कूरियर से है और मेरे नाम पर एक पार्सल में ड्रग्स मिले हैं। "
         "फिर कहा पुलिस आएगी और गिरफ्तार करेंगे। फिर कॉल ट्रांसफर कर दिया किसी सीनियर अधिकारी को। "
         "उसने कहा किसी को मत बताना और फोन मत काटना। फिर बोला 10 मिनट में दोबारा कॉल करेंगे।")
ENGLISH = ("A man called saying he is from customs. He said a parcel in my name had illegal passports and a case "
           "is registered. He told me not to tell anyone and to stay on the line. Then he asked me to install AnyDesk.")
KANNADA = ("ಒಬ್ಬರು ಕರೆ ಮಾಡಿ ತಾನು ಪೊಲೀಸ್ ಅಧಿಕಾರಿ ಎಂದು ಹೇಳಿದರು. ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ ಮನಿ ಲಾಂಡರಿಂಗ್ ಕೇಸ್ ದಾಖಲಾಗಿದೆ, "
           "ಬಂಧನ ಆಗುತ್ತದೆ ಎಂದರು. ಯಾರಿಗೂ ಹೇಳಬೇಡಿ ಎಂದರು.")
LEGIT = ("The bank called to say my new credit card has been dispatched and will arrive by Friday. "
         "They said never share your OTP with anyone.")


@pytest.fixture(autouse=True)
def fresh_db():
    store.init(reset=True)


def test_same_script_in_three_languages():
    for text, lang in ((HINDI, "hi"), (ENGLISH, "en"), (KANNADA, "kn")):
        r = analyze_text(text, None)
        assert r["language"] == lang
        assert r["risk"] == "high"
        assert r["match"]["id"] == "digital-arrest", text


def test_predicts_next_step():
    r = analyze_text(HINDI, None)
    assert r["advice"]["prediction"]["type"] == "video"
    assert r["match"]["position"] == 5


def test_legit_call_is_not_flagged():
    r = analyze_text(LEGIT, None)
    assert r["risk"] == "low"
    assert r["match"] is None
    assert "otp" not in [h["step"] for h in r["heard"]]


def test_shared_report_teaches_new_step_across_languages():
    matcher.learn(extract(HINDI)["sequence"], "hi", "Courier company")
    before = analyze_text(ENGLISH, None)
    assert "remote_app" in [e["type"] for e in before["match"]["extra"]]
    assert "Hindi" in before["advice"]["speech"]
    ex = extract(ENGLISH)
    out = matcher.learn(ex["sequence"], "en", ex["agency"])
    assert "remote_app" in out["added_steps"]
    after = analyze_text(KANNADA, None)
    assert "remote_app" in [s["type"] for s in after["match"]["steps"]]
    assert after["match"]["reports_today"] == 2


def test_hinglish_and_amounts():
    ex = extract("ek aadmi ne call kiya bola wo police se hai, aapke naam pe drugs wala parcel mila hai, "
                 "giraftar karenge, kisi ko mat batana aur 50000 rupaye bhejo turant")
    assert ex["language"] == "hi"
    assert {"authority", "problem", "threat", "isolation", "payment"} <= set(ex["sequence"])
    assert 50000 in ex["amounts"]


def test_already_paid_puts_1930_first():
    r = analyze_text(ENGLISH + " I already sent 20,000 rupees.", None)
    assert "1930" in r["advice"]["lines"][0]


def test_report_flow():
    s = report.start(extract(HINDI), None, "en")
    assert s["field"] == "when"
    s = report.answer(s["slots"], s["context"], "when", "today at 3 pm", "en")
    s = report.answer(s["slots"], s["context"], "number", "nine eight... 98765 43210", "en")
    assert s["slots"]["number"] == "98765 43210"
    s = report.answer(s["slots"], s["context"], "lost", "haan", "en")
    s = report.answer(s["slots"], s["context"], "amount", "48 hazaar", "en")
    assert s["slots"]["amount"] == "₹48,000"
    s = report.answer(s["slots"], s["context"], "mode", "phonepe", "en")
    s = report.answer(s["slots"], s["context"], "txn", "skip", "en")
    assert s["money_lost"] and "₹48,000" in s["report"] and "UPI" in s["report"]


def test_counter_question_for_current_step():
    r = analyze_text(HINDI, None)
    assert r["advice"]["say"]["type"] == "isolation"


def test_drill_uses_learned_steps_and_judges_replies():
    from app import drill
    matcher.learn(extract(ENGLISH)["sequence"], "en", "Customs")
    d = drill.script("digital-arrest", "hi")
    assert any(t["step"] == "remote_app" and t["learned"] for t in d["turns"])
    assert drill.judge("authority", "aapka badge number kya hai, main thane pe call karunga", "hi")["verdict"] == "safe"
    j = drill.judge("payment", "ok I'll send it", "en")
    assert j["verdict"] == "comply" and j["end"] and "48,000" in j["cost"]
    assert drill.judge("handoff", "ji theek hai", "hi") == {**drill.judge("handoff", "ji theek hai", "hi"), "end": False}


@pytest.mark.parametrize("text", [
    "Our office IT helpdesk called, said they will remotely access my laptop tomorrow for the Windows update.",
    "Our college IT department said they need access to your laptop to install the exam software.",
    "My manager called and asked me to download the file from the shared drive and send the report.",
    "I went to the shop to buy a gift card for my nephew's birthday.",
    "ಬ್ಯಾಂಕ್ ನಿಂದ ಕರೆ ಬಂತು, ಯಾರಿಗೂ OTP ಹೇಳಬೇಡ ಎಂದು ಹೇಳಿದರು. ಬ್ಯಾಂಕ್ ಎಂದಿಗೂ OTP ಕೇಳುವುದಿಲ್ಲ.",
    "Bank se call aaya tha, unhone bola ki kabhi bhi apna OTP kisi ko mat batana. Bas yeh reminder tha.",
])
def test_adversarial_genuine_calls_not_flagged(text):
    assert analyze_text(text, None)["risk"] == "low"


@pytest.mark.parametrize("text", [
    "He said he's from Microsoft support, my computer is infected, asked me to give him remote access and then to buy gift cards and read the codes.",
    "Caller from the bank said my account will be blocked and asked me to tell the OTP.",
])
def test_adversarial_scams_still_flagged(text):
    assert analyze_text(text, None)["risk"] == "high"
