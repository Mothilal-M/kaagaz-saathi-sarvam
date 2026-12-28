# Hackathon plan, Dec 25 to 30

## What the official page says (sarvam.ai/year-end-hackathon, read Dec 23)

* Kickoff Dec 25: "building starts" and the leaderboard goes live. Submissions close Dec 30. Winners after Dec 30 on Discord and email.
* Solo or teams of up to 4. Every project needs at least one Sarvam product; using more earns more points.
* Score: live leaderboard 10%, judges' full review 90%. Judges also pick the track winners.
* Leaderboard points come from: public GitHub repo scans (which Sarvam products the code uses, and on how many days you commit), social posts tagging @SarvamAI and @SarvamForDevs (added through the "Add a social post" form), progress updates through the update form, and 5 community points for detailed product feedback.
* 8 tracks: seven New Year resolution tracks (names not published yet) and one Beta Testers track with early access to Sarvam's latest TTS model. One winner and a "mystery reward" per track; you pick one main track when you submit.
* Not stated anywhere public: whether code written before Dec 25 is allowed, the final submission format, the judging criteria. The page says to ask on Discord.

## What Sarvam's registration email adds (Luma, Dec 23)

* Event time: Friday 25 December 0:00 to 30 Dec 00:00, IST. The page only says "submissions close Dec 30", with no time. Until Discord says otherwise, **treat the evening of Dec 29 as the last safe time to submit.**
* **Required before Dec 25:** log in to Sarvam's Indus platform so they can allocate your hackathon credits. Then join the Discord and create your API key.
* The seven tracks: Read More Books, Hit the Gym, Save More Money, Learn a New Skill, Stop Procrastinating ("an agent that gets everyday tasks done for you"), Call Family More, Post More Online (best social post about your build journey).
* Added Dec 24 (host mail): an **Open Initiative** track for ideas that fit no other track, and **Beta Testers** early access to Sarvam's latest TTS model until Dec 30. Sarvam asks entrants not to name that model or share its link publicly.
* Best fit for Kaagaz Saathi: **Stop Procrastinating** (paperwork is the chore people put off; the agent reads it, says what to do and sets the reminder). Second choice: Save More Money (avoid late fees and scams). Beta Testers is worth it only if the preview voice clearly sounds better in Telugu and Hindi on your first run: the app can switch to it with two environment variables (see docs/DAY1.md). Open Initiative is the fallback for ideas with no fitting track, which isn't the case here.
* Discord channels: #community-corner for help, #community-buildathons to share progress.

## First thing to settle

This code was written on Dec 23. Before you publish it, ask on the Discord whether work prepared before kickoff is allowed. If it isn't, treat this folder as the design and rebuild it during the sprint; the plan below still works.

## Day by day

Every day has real work, so the repo gets honest commits on each day of the sprint.

Updated Dec 28: the plan is now two days. Checkpoints 2 and 3 closed without entries; the final review counts most.

| Day | Work | Points |
|---|---|---|
| Dec 28 | Follow docs/DAY1.md: Indus key, smoke test, first recording, first commit and public repo, leaderboard update, Post 1. | Repo scan, update, post |
| Dec 29 | Morning: test 2 or 3 real papers, tell me what to fix, commit. Afternoon: record the 2-minute demo video (docs/DEMO_SCRIPT.md), send product feedback, Post 2 with the video. Evening: **submit** with docs/SUBMISSION.md before midnight. | Submission, post, feedback, repo scan |

## Social post drafts (yours to post)

**Post 1 (Dec 28)**
Lots of families get bills and notices they can't fully read. For the #SarvamYearEndHackathon I'm building Kaagaz Saathi: snap any bill or notice, hear what it means in Telugu (or 10 other languages), and ask questions by voice. Built on @SarvamAI Vision, 105B, Mayura, Saaras and Bulbul. @SarvamForDevs

**Post 2 (Dec 29, with the demo video)**
Kaagaz Saathi demo: a Telugu summary of an electricity bill, then I ask in Hindi and it answers in Hindi, no settings changed. Five @SarvamAI products and a 10xGraph agent. Code is open source. @SarvamForDevs

Edit these into your own words before posting.
