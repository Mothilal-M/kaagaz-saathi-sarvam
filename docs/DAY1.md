# Today (Dec 28): first live run, recording and first commit

Checkpoints 2 and 3 have closed, so today is only about getting the real app running and public. About 70 minutes:

1. Log in to Indus, check the credits, create the API key (10 min).
2. Set up and run the live smoke test (20 min). Paste any FAIL line in the task thread and I'll fix the code.
3. Try the sample bill and one real paper in the app, and screen-record 30 seconds of it working (15 min). This is also the start of your demo video.
4. First commit and public repo, then the leaderboard update form (15 min).
5. Post 1 from docs/PLAN.md, tagging @SarvamAI and @SarvamForDevs (5 min).
6. Post the Discord question if you still want an answer (5 min).

Run these on your own laptop. Nothing here posts or publishes until step 4.

## 1. Credits and key
Log in to Indus once (Sarvam's host says this makes them retry the 1,000 hackathon credits). Create your API key there. If the credits still don't show, ask in #community-buildathons on Discord.

## 2. Set up
```bash
unzip kaagaz-saathi.zip && cd kaagaz-saathi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest                      # 24 tests, no key needed
```

## 3. Your key, without it landing in shell history
```bash
read -s -p "Sarvam key: " SARVAM_API_KEY && export SARVAM_API_KEY && echo
```

## 4. First live run
```bash
python scripts/smoke_live.py          # one call to each Sarvam product, prints OK or FAIL
uvicorn kaagaz.app:app --port 8000    # then open http://localhost:8000 and try the sample bill
```
Paste any FAIL line back here and I'll fix the code.

**Beta Testers track only:** set the preview model and a voice from the docs in Sarvam's Dec 24 "Beta Testers" email, through environment variables so the name never goes into the repo:
```bash
export KAAGAZ_TTS_MODEL=...    # the preview model id from that email's docs
export KAAGAZ_TTS_SPEAKER=...  # a voice from the same page
```
Sarvam asked entrants not to name that model or share its link in public. In posts, call it "Sarvam's latest TTS model".

## 5. First commit and public repo (your call; this publishes the code)
```bash
git init -b main
git add .
git commit -m "Kaagaz Saathi: read bills and notices aloud in 11 Indian languages"
gh repo create kaagaz-saathi-sarvam --public --source . --push
```
Nine other public repos on GitHub are already called kaagaz-saathi, several with a similar paperwork idea, so the name above adds -sarvam to keep yours easy to find. Check `git status` first: `.env` and `smoke_answer.mp3` are ignored and must not be committed.

Then send a leaderboard update with the repo link through the hackathon's update form.
