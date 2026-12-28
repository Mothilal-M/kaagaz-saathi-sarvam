"""One cheap call to each Sarvam product, to check your key and the live API.

Run from the project folder, with SARVAM_API_KEY set:
    python scripts/smoke_live.py

It reads the sample bill, makes the summary card, translates one line to Telugu,
speaks it (saved to smoke_answer.mp3), transcribes that audio back, and asks the
10xGraph agent one question. Each step prints OK or the error.
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kaagaz import config  # noqa: E402
from kaagaz.agent import ask, build_graph  # noqa: E402
from kaagaz.sarvam import SarvamServices  # noqa: E402


async def step(name, coro):
    start = time.perf_counter()
    try:
        result = await coro
        print(f"OK   {name} ({time.perf_counter() - start:.1f}s)")
        return result
    except Exception as exc:  # show every failure, keep going
        print(f"FAIL {name}: {type(exc).__name__}: {exc}")
        return None


async def main() -> int:
    key = config.api_key()
    if not key:
        print("Set SARVAM_API_KEY first.")
        return 1
    svc = SarvamServices(key)
    sample = (ROOT / "samples" / "sample_bill.png").read_bytes()

    text = await step("Sarvam Vision reads the sample bill", svc.read_document(sample, "sample_bill.png", "en-IN"))
    if text:
        print("     ", text[:160].replace("\n", " | "))
    card = await step("Sarvam 105B summary card", svc.summarize(text or "Electricity bill. Due 2027-01-03. Pay Rs 1,558.72."))
    if card:
        print("     ", card)
    line = await step("Mayura translation to Telugu", svc.translate("Pay the bill by 3 January.", "te-IN"))
    if line:
        print("     ", line)
    audio = await step(f"Bulbul speech ({config.tts_model()})", svc.speak(line or "Namaste", "te-IN"))
    if audio:
        (ROOT / "smoke_answer.mp3").write_bytes(audio)
        print("      saved smoke_answer.mp3")
        heard = await step("Saaras v4 transcribes it back", svc.transcribe(audio, "smoke_answer.mp3"))
        if heard:
            print("     ", heard)
    graph = build_graph()
    answer = await step(
        "10xGraph agent on Sarvam 105B",
        ask(graph, thread_id="smoke", question="When is the last date to pay?",
            document_text=text or "Due Date: 2027-01-03", language_name="English"),
    )
    if answer:
        print("     ", answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
