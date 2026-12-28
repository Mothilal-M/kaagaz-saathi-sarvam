# Checkpoint 3 ("The Stranger Test"), due Dec 27, 11:59 PM IST

Sarvam's host (Dec 27 email "Checkpoint 3 is live") asks you to hand the app to someone who has never seen it, explain nothing, and watch. The form link is in that email. Late joiners are welcome, so this works even though Checkpoint 2 was missed.

Do this after your live run works (docs/DAY1.md steps 1 to 3).

## The test (10 minutes)

1. **Pick the tester:** anyone who has never seen Kaagaz Saathi. Best is someone who actually gets bills or notices they find hard to read.
2. **Ask before you record:** "Can I record the screen and your hands while you try this? Not your face." Record only if they say yes.
3. **Set up:** app open at http://localhost:8000 (or on your phone through the tunnel in the README). Have a real paper or the printed sample bill nearby.
4. **Say only this:** "This app helps with papers like bills. Try it on this one." Then stay quiet.
5. **Watch and note** (don't help unless they're stuck for a minute):
   - Did they find the language picker and choose their language?
   - Did they find the camera or upload button, or try the sample button?
   - Did they wait for the reading, or think it was broken?
   - Did they understand the spoken summary? Ask them afterwards what the bill said.
   - Did they find the mic? Did they hold it, or just tap it?
   - Anything they said out loud ("where do I...", "what is...").
6. **After:** ask "What was confusing?" and "Would you use this?"

## Answers to fill (only from what really happened)

- **Who tried it:** e.g. "A family member in their 50s who reads Telugu more easily than English" (no names).
- **Could they use it without help:** yes / partly / no, and where you stepped in.
- **Where they got stuck or what surprised them:** from your notes.
- **One thing I fixed, or will fix:** pick from below or your own.
- **Recording link:** Drive, "Anyone with the link".

## Likely sticking points and the fix I can make the same day

| If they... | Fix |
|---|---|
| Tapped the mic instead of holding it | Make the mic work with tap to start, tap to stop |
| Thought it froze while reading | Show progress steps ("Reading the paper", "Making the summary", "Speaking") |
| Missed the language picker | Ask "Which language?" as the first screen, with big buttons |
| Didn't understand the summary | Shorter, simpler summary with numbers said in words |
| Couldn't find the upload button | One big "Take a photo" button first, sample button smaller |

Tell me which one in the task thread and I'll make the change in the code.
