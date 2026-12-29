# Final submission (Dec 29)

The form link is in Sarvam's mail "Final submissions are open. Ship it!" (Dec 29). The deadline is **Dec 29, 11:59 PM IST**. Sarvam asks for: every member's name and email, one track, a demo video of about 2 minutes (the problem, your solution and it working), a public repo with a README (what it does, how to run it, which Sarvam products), no keys in the code, and a live link only if deployed. Open every link in a private window before you submit.

**Team:** solo, Mothilal M, with the email you registered on Luma.

## Entry text

**Project name:** Kaagaz Saathi

**Tagline:** Photo any bill or notice, hear what it means in your language, and never miss its due date.

**Track:** Stop Procrastinating ("an agent that gets everyday tasks done for you"). Second choice: Save More Money.

**Sarvam products used:** Document AI (Sarvam Vision), Sarvam 105B, Mayura, Saaras v4, Bulbul v4.

**Description (about 160 words)**

Millions of Indians get papers they can't fully read: electricity bills with disconnection notices, bank letters, municipal notices, school circulars. They put them aside, ask someone later, or miss the date. Kaagaz Saathi explains them in 11 Indian languages and keeps track of what is due.

You photograph the paper. Sarvam Vision reads it and Sarvam 105B finds what matters: amount, last date, steps, warnings and a scam check. Mayura puts the whole card in your language and Bulbul reads it aloud. Then hold the mic and ask anything in any Indian language: Saaras v4 detects the language, a 10xGraph agent on Sarvam 105B looks up the exact lines in the paper, and Bulbul answers in the language you spoke.

Every paper is saved in My papers with a countdown to its due date and a checklist. One tap adds a calendar reminder or sends the summary to family on WhatsApp. It only explains: it never pays or signs anything.

**Links**
* GitHub: https://github.com/Mothilal-M/kaagaz-saathi-sarvam
* Demo video: (your link)
* Live link: leave empty unless you deploy it

**Built by:** Mothilal M

## Recording checklist (2 minutes, follow docs/DEMO_SCRIPT.md)

1. `git pull`, set the key, start uvicorn, press Ctrl+F5 on the page. Try the sample once before recording.
2. Use Brave at phone width (F12, then the phone icon, about 400 px), so it looks like the phone app.
3. Record with Win+Alt+R, or OBS if you want your voice and the app audio together. Check that the app's voice is heard.
4. Show, in order: the sample bill in Telugu with the voice playing, the safety badge, countdown and steps, one voice question in Telugu and one in Hindi, ticking a step and My papers, then switching the language to Hindi.
5. Use only the sample bill or your own papers, and blur any real names or numbers.
6. Upload to YouTube as Unlisted (or Google Drive with "anyone with the link"), then open the link in a private window to check it plays.

## Leaderboard points still open (from the hackathon page)

* Demo video: 10 points, and a README with setup steps adds 5 (the README already has them).
* Final submission in: moves progress to Shipped, 50 points.
* Product feedback form: 10 points once, with your registered email. Notes for it are below.
* Live link anyone can open: 10 points. This needs the app hosted with your key, for example on Hugging Face Spaces with the key as a secret. It is optional, and it spends your credits when strangers use it.
* A commit on Dec 29 adds a streak day.

## Notes for the product feedback form (put them in your own words)

* Mayura: the mode `modern-colloquial` leaves many English words in Hindi ("Amount pay करना है"), which is hard for older readers. The docs don't say what each mode does, and they give two different input limits (1000 and 2000 characters).
* Document AI: the parse job is async. A short synchronous option for a single photo would make phone apps feel faster.
* Docs: some of docs.sarvam.ai blocked automated fetches, so building from scripts needed workarounds.
