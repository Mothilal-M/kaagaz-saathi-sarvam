"""FastAPI server for Kaagaz Saathi.

Run:  uvicorn kaagaz.app:app --reload
Then open http://localhost:8000 on your phone or laptop.
"""

from __future__ import annotations

import base64
import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any, Awaitable, Callable

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response

from . import config
from .sarvam import FakeSarvam, SarvamError, Services, make_services

STATIC = Path(__file__).parent / "static"
SAMPLES = Path(__file__).parent.parent / "samples"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_AUDIO_BYTES = 5 * 1024 * 1024
MAX_DOCUMENTS = 200

Answerer = Callable[..., Awaitable[str]]


@dataclass
class DocSession:
    text: str
    card: dict[str, Any]
    language: str
    created: datetime = field(default_factory=lambda: datetime.now(UTC))


def spoken_summary(card: dict[str, Any]) -> str:
    """Turn the summary card into a few sentences that read well aloud."""
    parts = [f"This paper is: {card.get('document_type') or 'a document'}"]
    if card.get("from_whom"):
        parts[0] += f", from {card['from_whom']}"
    parts[0] += "."
    if card.get("one_line"):
        parts.append(card["one_line"])
    if card.get("amount_due"):
        parts.append(f"Amount to pay: {card['amount_due']}.")
    if card.get("due_date"):
        parts.append(f"Last date: {_pretty_date(card['due_date'])}.")
    for action in card.get("actions") or []:
        parts.append(action if action.endswith(".") else action + ".")
    for warning in card.get("warnings") or []:
        parts.append(warning if warning.endswith(".") else warning + ".")
    if card.get("scam_risk") == "high":
        parts.append(
            "Be careful. This looks like it could be a scam. Do not share any OTP or PIN, "
            "and check with the office directly."
        )
    return " ".join(parts)


def _pretty_date(value: str) -> str:
    try:
        return date.fromisoformat(value[:10]).strftime("%d %B %Y").lstrip("0")
    except ValueError:
        return value


def reminder_ics(card: dict[str, Any]) -> str | None:
    """A calendar reminder one day before the due date."""
    due = card.get("due_date")
    if not due:
        return None
    try:
        day = date.fromisoformat(due[:10])
    except ValueError:
        return None
    remind = day - timedelta(days=1)
    title = f"Pay or act on: {card.get('document_type') or 'document'}"
    desc = (card.get("one_line") or "").replace("\n", " ").replace(",", "\\,")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    return "\r\n".join(
        [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Kaagaz Saathi//EN",
            "BEGIN:VEVENT",
            f"UID:{uuid.uuid4()}@kaagaz-saathi",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{remind.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{day.strftime('%Y%m%d')}",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{desc} Last date {day.isoformat()}.",
            "BEGIN:VALARM",
            "TRIGGER:-PT0M",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{title}",
            "END:VALARM",
            "END:VEVENT",
            "END:VCALENDAR",
            "",
        ]
    )


async def demo_answer(*, question: str, document_text: str, language_name: str, **_: Any) -> str:
    return (
        f"({language_name}, demo answer) The last date is 3 January 2027. That is the due "
        "date printed on the bill. Pay Rs 1,558.72 before then to avoid the Rs 25 late fee."
    )


def create_app(services: Services | None = None, answerer: Answerer | None = None) -> FastAPI:
    services = services or make_services()
    demo = isinstance(services, FakeSarvam)

    if answerer is None:
        if demo:
            answerer = demo_answer
        else:
            from .agent import ask, build_graph

            graph = build_graph()

            async def answerer(**kwargs: Any) -> str:  # type: ignore[no-redef]
                return await ask(graph, **kwargs)

    app = FastAPI(title="Kaagaz Saathi", version="0.1.0")
    app.state.services = services
    app.state.docs: dict[str, DocSession] = {}

    def _get(doc_id: str) -> DocSession:
        session = app.state.docs.get(doc_id)
        if session is None:
            raise HTTPException(404, "This document has expired. Please upload it again.")
        return session

    def _remember(session: DocSession) -> str:
        docs = app.state.docs
        if len(docs) >= MAX_DOCUMENTS:
            oldest = min(docs, key=lambda k: docs[k].created)
            docs.pop(oldest)
        doc_id = uuid.uuid4().hex
        docs[doc_id] = session
        return doc_id

    @app.exception_handler(SarvamError)
    async def _sarvam_error(_, exc: SarvamError):
        return JSONResponse({"detail": str(exc)}, status_code=502)

    @app.get("/")
    async def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health")
    async def health():
        return {
            "ok": True,
            "mode": "demo" if demo else "live",
            "sarvam_products": {
                "document_reading": config.VISION_MODEL,
                "summary_and_agent": config.CHAT_MODEL,
                "translation": config.TRANSLATE_MODEL,
                "speech_to_text": config.STT_MODEL,
                "text_to_speech": config.tts_model(),
            },
        }

    @app.get("/api/languages")
    async def languages():
        return [
            {"code": lang.code, "name": lang.name, "native": lang.native}
            for lang in config.LANGUAGES.values()
        ]

    async def _process(data: bytes, filename: str, language: str, doc_language: str):
        lang = config.get_language(language)
        doc_lang = config.get_language(doc_language or "en-IN")
        text = await services.read_document(data, filename, doc_lang.code)
        card = await services.summarize(text)
        english = spoken_summary(card)
        local = await services.translate(english, lang.code, "en-IN")
        audio = await services.speak(local, lang.code)
        doc_id = _remember(DocSession(text=text, card=card, language=lang.code))
        return {
            "doc_id": doc_id,
            "language": lang.code,
            "card": card,
            "summary_english": english,
            "summary_local": local,
            "audio_b64": base64.b64encode(audio).decode(),
            "has_reminder": bool(reminder_ics(card)),
            "document_text": text[:4000],
        }

    @app.post("/api/documents")
    async def upload_document(
        file: UploadFile = File(...),
        language: str = Form(config.DEFAULT_LANGUAGE),
        doc_language: str = Form("en-IN"),
    ):
        data = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(data) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "Please upload a file under 10 MB.")
        if not data:
            raise HTTPException(400, "The file is empty.")
        return await _process(data, file.filename or "document", language, doc_language)

    @app.post("/api/sample")
    async def sample_document(language: str = Form(config.DEFAULT_LANGUAGE)):
        path = SAMPLES / "sample_bill.png"
        return await _process(path.read_bytes(), path.name, language, "en-IN")

    @app.post("/api/documents/{doc_id}/ask")
    async def ask_question(
        doc_id: str,
        language: str = Form(config.DEFAULT_LANGUAGE),
        text: str | None = Form(None),
        audio: UploadFile | None = File(None),
    ):
        session = _get(doc_id)
        lang = config.get_language(language)
        detected = None
        question = (text or "").strip()
        if not question and audio is not None:
            data = await audio.read(MAX_AUDIO_BYTES + 1)
            if len(data) > MAX_AUDIO_BYTES:
                raise HTTPException(413, "Please keep the question under 30 seconds.")
            question, detected = await services.transcribe(
                data, audio.filename or "question.webm", None
            )
            # Answer in the language the person actually spoke, if we support it.
            if detected in config.LANGUAGES:
                lang = config.LANGUAGES[detected]
        if not question:
            raise HTTPException(400, "Please ask a question by voice or text.")
        answer = await answerer(
            thread_id=doc_id,
            question=question,
            document_text=session.text,
            language_name=lang.name,
        )
        if not answer:
            answer = "Sorry, I could not find an answer. Please ask in another way."
        audio_out = await services.speak(answer, lang.code)
        return {
            "question": question,
            "detected_language": detected,
            "language": lang.code,
            "answer": answer,
            "audio_b64": base64.b64encode(audio_out).decode(),
        }

    @app.get("/api/documents/{doc_id}/reminder.ics")
    async def reminder(doc_id: str):
        ics = reminder_ics(_get(doc_id).card)
        if not ics:
            raise HTTPException(404, "This document has no due date.")
        return Response(
            ics,
            media_type="text/calendar",
            headers={"Content-Disposition": 'attachment; filename="kaagaz-reminder.ics"'},
        )

    return app


app = create_app()
