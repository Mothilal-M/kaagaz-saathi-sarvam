# Checkpoint 2 ("It's Alive!"), due Dec 26, 11:59 PM IST

Sarvam's host asked for five things on the Checkpoint 2 form (link in the "Checkpoint 2 is live" email, Dec 26). Paste the answers below, but only claim what worked in your own run: if a step failed in `scripts/smoke_live.py`, drop it from "product" and "what it does".

## Answers to paste

**The problem and what I'm building**
Many people in India get electricity bills, bank letters and government notices they can't fully read, so they miss due dates, pay late fees or fall for OTP scams. I'm building Kaagaz Saathi: you photograph any paper and hear what it means in your own language, then ask questions about it by voice.

**Sarvam product or model**
Sarvam Vision (Document AI), Sarvam 105B, Mayura, Saaras v4 and Bulbul v4.

**What it does in my project**
Sarvam Vision reads the photo of the paper. Sarvam 105B turns it into a summary card: what it is, amount to pay, last date, what to do and a scam check. Mayura translates the summary into the user's language and Bulbul reads it aloud. For questions, Saaras v4 turns speech into text and detects the language, and the answer comes back in that same language.

**How I connected it (2 or 3 lines)**
A FastAPI backend calls Sarvam through the official sarvamai Python SDK: doc_ai.parse, chat.completions_v2 with a JSON schema, text.translate, speech_to_text.transcribe and text_to_speech.convert. The question answering is a 10xGraph agent running on Sarvam 105B through the OpenAI-compatible /v2 chat endpoint, with a tool that looks up exact lines in the paper.

## 15-second recording plan

The sample bill takes a while to read, so run it once before you record and trim the wait.

1. Start the app (`uvicorn kaagaz.app:app --port 8000`) and pick **తెలుగు · Telugu**.
2. Start a screen recording (Windows: Win+Alt+R, Mac: Cmd+Shift+5, phone: the screen recorder in quick settings). Turn on system sound.
3. **0 to 3 s:** tap **Try with a sample electricity bill**.
4. **3 to 5 s:** cut the loading wait in the edit, or keep a 2-second glimpse of "Reading your paper…".
5. **5 to 15 s:** the card appears with the amount and last date, and the Telugu summary plays out loud.
6. Upload it so anyone with the link can view it (Google Drive with "Anyone with the link", or YouTube unlisted), and paste that link in the form.

If the app isn't running yet, a fallback: record the terminal running `python scripts/smoke_live.py` (about 10 seconds), then play `smoke_answer.mp3` for 5 seconds.
