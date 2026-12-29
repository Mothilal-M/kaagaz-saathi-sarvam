# Kaagaz Saathi 📄🗣️

**Point your phone at any bill, notice or official letter. Hear what it means in your own language. Ask questions by voice.**

Millions of people in India get papers they can't fully read: an electricity bill with a disconnection notice, a bank letter about KYC, a court or municipal notice, a school circular, a prescription. They usually ask a son or a neighbour, or they guess. Kaagaz Saathi ("paper friend") is that helper, in 11 Indian languages, built entirely on Sarvam AI.

## What it does

1. **Snap or upload** a photo or PDF of the paper.
2. **Sarvam Vision** reads it, including Indic scripts and tables.
3. **Sarvam 105B** turns it into a summary card: what it is, who sent it, amount to pay, last date, what to do, warnings and a scam check.
4. **Mayura** puts the whole card into your language, labels and steps included, and **Bulbul v4** reads it aloud. Switch the language and the same paper is explained again without reading it twice. Tap **Slower** to hear it at 0.8x.
5. **Hold the mic and ask anything** ("What happens if I pay late?", "ఈ బిల్లు ఎప్పటిలోగా కట్టాలి?"). **Saaras v4** detects the language you spoke, a **10xGraph** agent on Sarvam 105B looks up the exact lines in the paper, and Bulbul answers in that same language.
6. **Act on it.** Tick off each step, add a reminder for the day before the due date (.ics calendar file), or send the summary to family on WhatsApp.
7. **My papers** keeps every paper you read on your phone, sorted by the nearest due date with a countdown, so nothing slips. It is stored in the browser only.
8. **A safety badge** on every paper says whether it looks genuine, needs a check, or may be a scam.

It works as an installable phone app (web app manifest) and follows the phone's dark mode.

It explains papers. It never pays, signs or shares anything, and it warns when a paper asks for an OTP or PIN.

## Sarvam products used

| Step | Sarvam product | Model |
|---|---|---|
| Read the photo or PDF | Sarvam Vision (Document AI parse) | `sarvam-vision-v1` |
| Summary card (structured JSON) and Q&A agent | Sarvam 105B | `sarvam-105b` |
| Summary in the user's language | Mayura | `mayura:v1` |
| Spoken questions, language auto-detect | Saaras v4 | `saaras:v4` |
| Spoken answers | Bulbul v4 Flash (falls back to Bulbul v3) | `bulbul:v4-flash` |

All model ids are in [`kaagaz/config.py`](kaagaz/config.py).

## How it is built

```
Phone browser (camera, mic)
        │
FastAPI (kaagaz/app.py)
 ├── Sarvam layer (kaagaz/sarvam.py, official `sarvamai` SDK)
 │     Vision parse → 105B summary card → Mayura → Bulbul
 │     Saaras v4 for voice questions
 └── 10xGraph agent (kaagaz/agent.py)
       MAIN: Agent(sarvam-105b via /v2 chat completions)
         ⇅ TOOL: search_document, days_until
       The paper lives in graph state, not in chat history.
```

* **Grounded answers.** The agent must call `search_document` before quoting amounts or dates, and the prompt treats any text inside the paper as data, never instructions.
* **Answer in the language you speak.** If you set Hindi but ask in Telugu, Saaras detects Telugu and the answer comes back in Telugu.
* **Long text is chunked** to fit Bulbul's and Mayura's per-request limits.
* **Phone photos** are wrapped into a PDF before parsing.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Python 3.12 or newer
pip install -r requirements.txt
cp .env.example .env          # then put your key in .env
export $(grep -v '^#' .env | xargs)
uvicorn kaagaz.app:app --host 0.0.0.0 --port 8000
```

On Windows (PowerShell):

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process Bypass
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SARVAM_API_KEY = Read-Host "Sarvam key"
uvicorn kaagaz.app:app --port 8000
```

Open http://localhost:8000. To try it from your phone on the same Wi-Fi, open `http://<your-laptop-ip>:8000` (the microphone needs HTTPS or localhost, so for phone voice use a tunnel such as `cloudflared tunnel --url http://localhost:8000`).

* `SARVAM_API_KEY` is read only from the environment, never from code. Create one on Sarvam's Indus platform (indus.sarvam.ai).
* `KAAGAZ_DEMO_MODE=1` runs the whole app with canned answers and no API calls, for UI work. Without a key the app also starts in demo mode and shows a banner.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

31 tests, no network needed: the API end to end with a fake Sarvam backend, the exact requests sent to each Sarvam endpoint (against a mock of `api.sarvam.ai`), and the 10xGraph tool loop against a mock chat endpoint.

## Roadmap

* WhatsApp bot: forward a photo, get a voice note back.
* Streaming TTS for faster first audio.
* Sarvam Document AI **Extract** for fixed forms such as fee receipts and ration card slips.

## License

MIT
