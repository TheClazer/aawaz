# AAWAZ

**Describe a suspicious call out loud. Hear where you are in the scam, and what the caller will most likely do next.**

Built for *Build for Bharat*, Round 2 · Theme: **Everyday access for all**

---

## The problem

Scam calls follow fixed scripts. The words, the language, the phone number and the "agency" change, but the steps don't: claim authority, invent a crime, threaten, isolate you, move you to video, then ask for money, an OTP or an app.

Most of these calls have a gap: "I'll transfer you to the CBI officer", "call back in 10 minutes with your account details", or the person hangs up shaken and unsure. Today, in that gap, people phone a son or daughter and say "someone called saying…". A general chatbot can tell you a scam is a scam. It can't tell you **what this particular script does next**, or that the same script was reported an hour ago in another language.

## What AAWAZ does

1. **You speak.** You tell AAWAZ what happened, the way you'd tell family, in Hindi, English, Kannada or a mix.
2. **Your call is turned into steps.** AAWAZ marks each step it hears in your own words (claims to be an official, threatens arrest, tells you to keep it secret, and so on). The steps don't depend on language.
3. **The steps are matched against known scripts.** AAWAZ shows where you are ("step 5 of 8") and **what usually comes next** ("they'll ask you to join a video call, and no police agency does that"). It speaks this back in the language you used.
4. **The network learns.** If you choose to share, only the step pattern is stored: no words, no number, no amount. When a report contains a step the script didn't have (for example, "asks you to install AnyDesk"), that step is added and the next person is warned about it. A Hindi report protects someone describing the same scam in Kannada.
5. **Live coaching on speaker.** With the call on speakerphone, AAWAZ follows it as it happens: the script fills in while the caller talks, and at each step it shows **what to say back**, a question or line that script can't survive ("What's your badge number and station? I'll call the station back myself."). It stays silent, so the caller hears nothing.
6. **Scam drill.** AAWAZ calls *you* as the scammer, reading the current script aloud in Hindi or English, including steps learned from reports that same day. You answer out loud, each reply is judged, and the call ends either with "you stopped it at step 2 of 9" or "you would have lost ₹48,000 at step 9". Families run it with their parents before a real call ever comes.
7. **Report by voice.** "Help me report this" asks only what the 1930 helpline and cybercrime.gov.in will ask: when, which number, money lost, how you paid, transaction ID. It reads the report back so it's ready to paste. AAWAZ does **not** file anything on your behalf.

On day one there are no user reports, so the network is seeded with scripts already published in public advisories (digital arrest, KYC/account block, electricity disconnection, SIM block by "TRAI", prize/refund).

## Run it (no API keys needed)

**With Docker (one command):**

```bash
docker compose up --build
```

Open http://localhost:8000. No `.env` is needed; `.env.example` lists the optional settings. The first voice recording downloads the on-device speech model once (kept in a volume).

**Without Docker:**

Needs Python 3.10+. The built web interface is included in `frontend/dist`, so Node.js isn't needed to run it.

Windows: double-click `run.bat`
macOS / Linux: `./run.sh`

This creates `.venv`, installs the requirements, and opens http://localhost:8000.

On the first voice recording, the on-device speech model (faster-whisper `small`, about 460 MB) downloads once. To skip it and use the browser's own speech recognition instead, set `AAWAZ_WHISPER=off` before running.

Manual run:

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
pip install -r backend/requirements-speech.txt       # optional, on-device speech
python -m uvicorn app.main:app --app-dir backend --port 8000
```

Tests:

```bash
pip install -r backend/requirements-dev.txt
cd backend && python -m pytest -q
```

Rebuilding the interface after editing `frontend/src` (needs Node 18+): `cd frontend && npm install && npm run build`

### Environment variables (all optional)

| Variable | Default | What it does |
|---|---|---|
| `AAWAZ_WHISPER` | `on` | `off` uses the browser's speech recognition instead of on-device Whisper |
| `AAWAZ_WHISPER_MODEL` | `small` | Any faster-whisper model size (`base`, `small`, `medium`) |
| `AAWAZ_SEMANTIC` | `off` | `on` enables the experimental semantic layer (needs `requirements-semantic.txt`) |
| `AAWAZ_DB` | `backend/aawaz.db` | Where scripts and anonymous reports are stored (SQLite) |

No secret keys are required anywhere.

## How it works

```
voice ──► speech to text ──► step extractor ──► script matcher ──► spoken advice
          (faster-whisper,    (phrase patterns     (weighted overlap     (browser speech
           Silero VAD; or      in English,          + order + "how far    synthesis in
           browser speech)     Hinglish, Hindi,     into the script")     hi / en / kn)
                               Kannada)                   │
                                                          ▼
                                          share (opt-in) ──► SQLite: scripts learn new steps
```

- **Step extractor** (`backend/app/extract.py`, `lexicon.py`): phrase patterns for 13 step types in English, romanised Hindi, Devanagari and Kannada, written for reported speech ("he said he's from customs", "usne kaha police aayegi"). Negation handling stops "the bank said never share your OTP" from counting as an OTP request. It also pulls out the claimed agency, apps named, amounts and phone numbers.
- **Matcher** (`matcher.py`): scores a call against each script by weighted step coverage, how much of the script up to your current step you've seen, and step order (longest common subsequence). The claimed agency only breaks ties. A script is a sequence of step codes, so language never enters the match.
- **Drill** (`drill.py`): turns each step of the live script into a caller line, then judges each reply as resisting, complying or hesitant. Complying at a costly step (payment, OTP, remote app, video) ends the call with what it would have cost.
- **Counter-lines** (`advice.py`): for each step, one thing to say that a real official would accept and a script can't get past.
- **Learning**: a shared report adds strong steps (weight ≥ 1) that the script was missing, at the position they occurred. A high-risk call that matches nothing starts a new script.
- **Privacy**: transcripts are never stored. The `reports` table holds step codes, language and agency type only.

### Open-source parts used

| Part | Project | License |
|---|---|---|
| On-device speech recognition | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (CTranslate2 port of OpenAI Whisper) | MIT |
| Voice activity detection | [Silero VAD](https://github.com/snakers4/silero-vad), bundled in faster-whisper | MIT |
| API server | [FastAPI](https://github.com/fastapi/fastapi), [Uvicorn](https://github.com/encode/uvicorn) | MIT / BSD |
| Interface | [React](https://github.com/facebook/react), [Vite](https://github.com/vitejs/vite) | MIT |
| Experimental semantic layer | [fastembed](https://github.com/qdrant/fastembed) + [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | Apache-2.0 |
| Fonts | Newsreader, IBM Plex Sans, Noto Sans Devanagari, Noto Sans Kannada | OFL |
| Evaluation data | [BothBosu/scam-dialogue](https://huggingface.co/datasets/BothBosu/scam-dialogue) | Apache-2.0 |

## Measured accuracy

Full method and reproduction steps: [docs/evaluation.md](docs/evaluation.md).

| Test | Result |
|---|---|
| Public English dataset ([BothBosu/scam-dialogue](https://huggingface.co/datasets/BothBosu/scam-dialogue), 320 test calls, US-style scams, not tuned on) | precision 0.95, recall 0.82, F1 0.88, false alarms on genuine calls 4% |
| Hindi / English / Kannada retellings written by the team (36 cases, 12 genuine calls) | 36/36 classified correctly, 24/24 scams matched to the right script, 0 false alarms |
| How early a script is recognised (`backend/tools/lead_time.py`) | 2-3 steps before the first ask for money, OTP, an app or ID in 4 of 5 scripts; the prize script asks for details at step 2, so there the warning comes at that step |

Ordinary calls that adversarial testing first flagged by mistake (a bank saying "never share your OTP", buying a gift card, an office IT helpdesk) are covered by tests. Neither evaluation includes speech-recognition errors.

## Honest limits

- AAWAZ never hears the call itself. Phones don't let apps capture call audio, and recording someone without consent is a legal problem. You describe the call.
- The step extractor is rule-based so it runs with no keys and explains every decision. Unusual wording can be missed. An experimental semantic layer (multilingual MiniLM via fastembed, `pip install -r backend/requirements-semantic.txt`, `AAWAZ_SEMANTIC=on`) catches more paraphrases but raised false alarms from 4% to 22% on the public set, so it ships off.
- Whisper's Kannada accuracy is weak. When Kannada is selected, AAWAZ uses the browser's recogniser if it's available (in Chrome, that sends audio to Google).
- Spoken output uses the voices installed on the device. Many Windows machines have no Kannada voice, so the advice is shown as text there.
- It matches a known pattern and tells you what that pattern usually does. It does not judge any individual caller's intent.

## Project layout

```
backend/app/       FastAPI app: extract, match, learn, advice, report, speech
backend/app/data/  scripts seeded from public advisories
backend/tests/     pytest
frontend/src/      React + TypeScript interface (built output in frontend/dist)
docs/              demo script
```
