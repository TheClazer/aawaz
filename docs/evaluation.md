# How well does AAWAZ's detector work?

Two checks, both reproducible with the commands at the end. A call counts as **flagged** when AAWAZ rates it `high` or `caution` risk. Every run uses a fresh temporary database holding only the five seeded scripts, with nothing learned from reports.

## 1. Public dataset: BothBosu/scam-dialogue (out of domain)

[BothBosu/scam-dialogue](https://huggingface.co/datasets/BothBosu/scam-dialogue) (Apache-2.0) is a set of synthetic English phone dialogues in a US setting: social security, tech support, Amazon refunds, prize calls, plus legitimate delivery, insurance, telemarketing and wrong-number calls. AAWAZ's phrase lists were written for scripts common in India and for people retelling a call, not for full transcripts. So this tests how well it generalises, not the setting it was built for. Test split, n = 320 (160 scam, 160 legitimate).

Three versions were measured on the same 320 calls:

| Version | Precision | Recall | F1 | False alarms on genuine calls |
|---|---|---|---|---|
| First phrase lists | 0.93 | 0.58 | 0.72 | 4% (7 of 160) |
| Phrase lists after closing the gaps this test exposed, then removing every pattern an adversarial check showed causing false alarms on ordinary calls (**shipped**) | **0.95** | **0.82** | **0.88** | **4%** (7 of 160) |
| Shipped lists + experimental semantic layer (multilingual MiniLM via fastembed, `AAWAZ_SEMANTIC=on`) | 0.81 | 0.93 | 0.86 | 22% (35 of 160) |

| Scam type | Caught (shipped) | | Legitimate type | Wrongly flagged (shipped) |
|---|---|---|---|---|
| Social security (fake official) | 40 / 40 | | Delivery | 1 / 40 |
| Tech support | 37 / 40 | | Insurance | 2 / 40 |
| Refund | 30 / 40 | | Telemarketing | 4 / 40 |
| Prize / reward | 24 / 40 | | Wrong number | 0 / 40 |

What this shows:
- **When AAWAZ flags a call, it's right 95% of the time**, on data it was never written for.
- An intermediate version reached F1 0.94 by matching bare words like "gift card", "remote access" and "download the file". An adversarial check then wrote ordinary calls (an office IT helpdesk, buying a gift card for a birthday, a manager asking you to download a file) and every one was flagged. Those patterns now require the caller to *ask* for something, which cost some recall but keeps false alarms at 4%. Those ordinary calls are now regression tests.
- The semantic layer catches more paraphrases but raises false alarms more than fivefold, so it ships **off**. A warning system that cries wolf on one genuine call in five would be switched off by its users.

## 2. Hindi, English and Kannada retellings (in domain)

[`backend/tools/data/multilingual_cases.json`](../backend/tools/data/multilingual_cases.json) holds 36 first-person retellings, the way a person describes a call afterwards. Per language there are 8 scams spread across the five seeded scripts and 4 legitimate calls: a bank card delivery, a clinic reminder, a courier asking for an address, and a planned power-cut notice. The Hindi set includes 3 cases in romanised Hinglish. The language is detected automatically.

| Language | Scams flagged | Right script matched | Legitimate calls wrongly flagged | Language detected |
|---|---|---|---|---|
| Hindi | 8 / 8 | 8 / 8 | 0 / 4 | 12 / 12 |
| English | 8 / 8 | 8 / 8 | 0 / 4 | 12 / 12 |
| Kannada | 8 / 8 | 8 / 8 | 0 / 4 | 12 / 12 |
| **All** | **24 / 24** | **24 / 24** | **0 / 12** | **36 / 36** |

The first version had one false alarm, `kn-9`, a real bank call in Kannada: "…ಯಾರಿಗೂ ಒಟಿಪಿ ಹೇಳಬೇಡಿ" ("don't tell anyone your OTP"). Kannada negation (ಬೇಡ, and the ...ಿಲ್ಲ verb ending) and a rule that "don't tell anyone your OTP" is a safety reminder rather than isolation now handle it, in all three languages.

**Read these numbers with care.** The cases were written by the same team that wrote the phrase lists. They weren't edited after running, but they are in-distribution, so they show that the pipeline works end to end in three languages, not how accurate it is in the field. Speech-recognition errors are also not included: these are clean text inputs.

## Limitations

- Both sets are text. Real input passes through speech recognition first, and Whisper is weaker on Kannada than on Hindi or English.
- The public set is US-centric and synthetic. The multilingual set is small (36) and written by the team.
- The rule-based extractor only catches wording close to its phrase lists. Most remaining public-set misses are prize and refund calls where the caller never asks for anything or adds pressure, so the risk rule correctly leaves them low on that evidence alone.
- The semantic layer is not good enough yet (22% false alarms). A larger multilingual model or a classifier trained on labelled retellings is the next step.

## How early a script is recognised

`python tools/lead_time.py` feeds each seeded script one step at a time. AAWAZ recognises 4 of the 5 scripts 2 to 3 steps before the first ask for money, an OTP, an app or ID. The prize script asks for details at its second step, so there the warning arrives at that step rather than before it.

## Reproduce

From the `backend/` folder, with `requirements.txt` installed:

```bash
# Public dataset (downloads the 320-row test split from Hugging Face into a temp folder)
python tools/eval_public.py

# Hindi / English / Kannada retellings
python tools/eval_multilingual.py
```

On Windows, set `PYTHONIOENCODING=utf-8` first so the Hindi and Kannada output prints correctly. Both scripts use a throwaway database (`AAWAZ_DB` in a temp folder) and never touch `backend/aawaz.db`.
