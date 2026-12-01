# How well does AAWAZ's detector work?

Two checks, both reproducible with the commands at the end. A call counts as **flagged** when AAWAZ rates it `high` or `caution` risk. Every run uses a fresh temporary database holding only the five seeded scripts, with nothing learned from reports.

## 1. Public dataset: BothBosu/scam-dialogue (out of domain)

[BothBosu/scam-dialogue](https://huggingface.co/datasets/BothBosu/scam-dialogue) (Apache-2.0) is a set of synthetic English phone dialogues in a US setting: social security, tech support, Amazon refunds, prize calls, plus legitimate delivery, insurance, telemarketing and wrong-number calls. AAWAZ's phrase lists were written for scripts common in India and for people retelling a call, not for full transcripts. So this tests how well it generalises, not the setting it was built for. Test split, n = 320 (160 scam, 160 legitimate).

| Metric | Value |
|---|---|
| Precision | **0.93** |
| Recall | 0.58 |
| F1 | 0.72 |
| False-positive rate on legitimate calls | **0.04** (7 of 160) |
| Accuracy | 0.77 |

| Scam type | Caught |   | Legitimate type | Wrongly flagged |
|---|---|---|---|---|
| Social security (fake official) | 36 / 40 | | Delivery | 1 / 40 |
| Prize / reward | 22 / 40 | | Insurance | 2 / 40 |
| Refund | 21 / 40 | | Telemarketing | 4 / 40 |
| Tech support | 14 / 40 | | Wrong number | 0 / 40 |

What this shows: when AAWAZ flags a call, it's nearly always right. It misses scams whose tactics aren't in its lists yet, mostly the US-specific ones.

**Phrases common in missed scams and rare in legitimate calls** (candidates to add to the phrase lists, not added yet):

| Phrase | In missed scams (of 67) | In legitimate calls (of 153) |
|---|---|---|
| "computer" / "virus" / "malware" (tech-support script) | 30 / 25 / 17 | 2 / 5 / 3 |
| "gift card" as a payment method | 18 | 0 |
| "social security number" (a request for an ID number) | 17 | 3 |
| "remote access" / "access to your computer" | 12 / 6 | 0 / 0 |
| "download" (without the word "app") | 13 | 0 |
| "bank account" / "account number" / "routing number" | 11 / 8 / 5 | 0 / 0 / 0 |
| "personal information" | 14 | 4 |
| "unauthorized" (transaction) | 6 | 0 |
| "Amazon / Microsoft refund department" as a claimed authority | ~19 refund misses | – |

## 2. Hindi, English and Kannada retellings (in domain)

[`backend/tools/data/multilingual_cases.json`](../backend/tools/data/multilingual_cases.json) holds 36 first-person retellings, the way a person describes a call afterwards. Per language there are 8 scams spread across the five seeded scripts and 4 legitimate calls: a bank card delivery, a clinic reminder, a courier asking for an address, and a planned power-cut notice. The Hindi set includes 3 cases in romanised Hinglish. The language is detected automatically.

| Language | Scams flagged | Right script matched | Legitimate calls wrongly flagged | Language detected |
|---|---|---|---|---|
| Hindi | 8 / 8 | 8 / 8 | 0 / 4 | 12 / 12 |
| English | 8 / 8 | 8 / 8 | 0 / 4 | 12 / 12 |
| Kannada | 8 / 8 | 8 / 8 | 1 / 4 | 12 / 12 |
| **All** | **24 / 24** | **24 / 24** | **1 / 12** | **36 / 36** |

The one false alarm is `kn-9`, a real bank call in Kannada: "…ಯಾರಿಗೂ ಒಟಿಪಿ ಹೇಳಬೇಡಿ" ("don't tell anyone your OTP"). Negation is handled in English and Hindi, but the Kannada form "ಹೇಳಬೇಡಿ" after "OTP" isn't yet, so the call was read as an OTP request.

**Read these numbers with care.** The cases were written by the same team that wrote the phrase lists. They weren't edited after running, but they are in-distribution, so they show that the pipeline works end to end in three languages, not how accurate it is in the field. Speech-recognition errors are also not included: these are clean text inputs.

## Limitations

- Both sets are text. Real input passes through speech recognition first, and Whisper is weaker on Kannada than on Hindi or English.
- The public set is US-centric and synthetic. The multilingual set is small (36) and written by the team.
- The rule-based extractor only catches wording close to its phrase lists. The public-set misses above are the clearest list of what to add next. A multilingual embedding layer is the planned fix for paraphrases.

## Reproduce

From the `backend/` folder, with `requirements.txt` installed:

```bash
# Public dataset (downloads the 320-row test split from Hugging Face into a temp folder)
python tools/eval_public.py

# Hindi / English / Kannada retellings
python tools/eval_multilingual.py
```

On Windows, set `PYTHONIOENCODING=utf-8` first so the Hindi and Kannada output prints correctly. Both scripts use a throwaway database (`AAWAZ_DB` in a temp folder) and never touch `backend/aawaz.db`.
