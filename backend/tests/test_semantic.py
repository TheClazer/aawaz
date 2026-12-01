import os
"""The semantic layer catches paraphrases the phrase rules miss, without flagging ordinary calls.

Skipped when fastembed isn't installed (it's optional: requirements-semantic.txt).
"""
import pytest

pytest.importorskip("fastembed")
if os.environ.get("AAWAZ_SEMANTIC", "off").lower() != "on":
    pytest.skip("semantic layer is opt-in (AAWAZ_SEMANTIC=on)", allow_module_level=True)

from app import semantic  # noqa: E402
from app.extract import extract  # noqa: E402

import importlib.util  # noqa: E402
from pathlib import Path  # noqa: E402

_spec = importlib.util.spec_from_file_location("aawaz_test_core", Path(__file__).with_name("test_core.py"))
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)
ENGLISH, HINDI, KANNADA, LEGIT = _core.ENGLISH, _core.HINDI, _core.KANNADA, _core.LEGIT

# Paraphrases written to differ from the prototype sentences. The phrase rules miss every one.
PARAPHRASES = [
    ("He insisted my webcam stay switched on while he questioned me.", "video"),
    ("He walked me through putting some support software on my mobile.", "remote_app"),
    ("He wanted the six digit number that just came by text message.", "otp"),
    ("usne kaha jo SMS mein chhe number aaye hain wo padh ke sunao", "otp"),
    ("उसने कहा इस मामले के बारे में अपने बच्चों को कुछ मत बताना", "isolation"),
]

ORDINARY = [
    LEGIT,
    "My son called to say he reached Pune safely and will call me tomorrow.",
    "The delivery boy said my Amazon parcel will come by evening, please keep cash ready.",
    "My doctor's clinic called to confirm my appointment on Monday at 10.",
    "Mera dost bola kal movie dekhne chalte hain, ticket main book kar dunga",
    "बेटी ने फोन करके बताया कि वह परीक्षा में पास हो गई",
    "The insurance agent called to remind me my policy renewal is due next month.",
    "My manager asked me to send the report by Friday.",
    "The gas agency said the cylinder will be delivered tomorrow morning.",
    "Customer care said my complaint has been resolved and asked me to rate the service.",
    "Papa ne bola shaam ko sabzi le aana",
]


@pytest.mark.parametrize("text,step", PARAPHRASES)
def test_catches_paraphrases_rules_miss(text, step):
    assert step not in extract(text)["sequence"]
    found = [h["step"] for h in semantic.find_steps(text, set(extract(text)["sequence"]))]
    assert step in found


@pytest.mark.parametrize("text", ORDINARY)
def test_ordinary_calls_get_no_semantic_steps(text):
    assert semantic.find_steps(text, set(extract(text)["sequence"])) == []


@pytest.mark.parametrize("text", [HINDI, ENGLISH, KANNADA])
def test_adds_nothing_wrong_to_rule_matched_samples(text):
    assert semantic.find_steps(text, set(extract(text)["sequence"])) == []


def test_hit_shape_matches_extractor():
    h = semantic.find_steps(PARAPHRASES[0][0], set())[0]
    assert {"step", "start", "end", "evidence", "via", "similarity"} <= set(h)
    assert PARAPHRASES[0][0][h["start"]:h["end"]] == h["evidence"]
