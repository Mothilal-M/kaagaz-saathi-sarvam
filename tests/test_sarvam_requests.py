"""Check the exact requests SarvamServices sends, against a mock of api.sarvam.ai."""

import asyncio
import base64
import io
import json

import httpx
from PIL import Image

from kaagaz.sarvam import SarvamServices


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buf, format="PNG")
    return buf.getvalue()


class MockSarvam:
    def __init__(self):
        self.requests: list[httpx.Request] = []
        self.status_polls = 0
        self.reject_v4_speaker = False
        self.reject_mode: str | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        if path.endswith("/doc-ai/v1/job/parse"):
            return httpx.Response(200, json={"job_id": "j1", "status": "pending", "run_id": "r1"})
        if path.endswith("/doc-ai/v1/job/j1/status"):
            self.status_polls += 1
            status = "running" if self.status_polls == 1 else "completed"
            return httpx.Response(200, json={
                "job_id": "j1", "status": status, "created_at": "x", "updated_at": "x",
                "usage": {"pages_processed": 1, "pages_total": 1}})
        if path.endswith("/doc-ai/v1/job/j1/results"):
            return httpx.Response(200, json={
                "type": "digitise", "job_id": "j1", "status": "completed",
                "usage": {"pages_processed": 1, "pages_total": 1},
                "documents": [{"pages": [{"page_num": 1, "blocks": [
                    {"text": "Due Date: 2027-01-03", "reading_order": 2},
                    {"text": "Electricity Bill", "reading_order": 1}]}]}]})
        if path.endswith("/speech-to-text"):
            return httpx.Response(200, json={
                "request_id": "a", "transcript": "ఎప్పటిలోగా?", "language_code": "te-IN"})
        if path.endswith("/translate"):
            body = json.loads(request.content)
            if self.reject_mode and body.get("mode") == self.reject_mode:
                return httpx.Response(400, json={"error": {"message": "bad mode", "code": "invalid_request_error"}})
            return httpx.Response(200, json={
                "request_id": "b", "translated_text": "T:" + body["input"],
                "source_language_code": "en-IN"})
        if path.endswith("/text-to-speech"):
            body = json.loads(request.content)
            if self.reject_v4_speaker and body.get("model") == "bulbul:v4-flash":
                return httpx.Response(400, json={"error": {"message": "bad speaker", "code": "invalid_request_error"}})
            return httpx.Response(200, json={"request_id": "c", "audios": [base64.b64encode(b"MP3").decode()]})
        if path.endswith("/v2/chat/completions"):
            card = {"document_type": "Electricity bill", "from_whom": "X", "one_line": "Pay.",
                    "amount_due": "Rs 10", "due_date": "2027-01-03", "actions": [],
                    "warnings": [], "scam_risk": "low"}
            return httpx.Response(200, json={
                "id": "x", "object": "chat.completion", "created": 1, "model": "sarvam-105b",
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": json.dumps(card)}}]})
        return httpx.Response(404, json={"error": {"message": path}})


def make():
    mock = MockSarvam()
    client = httpx.AsyncClient(transport=httpx.MockTransport(mock))
    return SarvamServices("test-key", poll_seconds=0, httpx_client=client), mock


def test_read_document_converts_photo_polls_and_orders_blocks():
    svc, mock = make()
    text = asyncio.run(svc.read_document(_png(), "bill.jpg", "en-IN"))
    assert text == "Electricity Bill\nDue Date: 2027-01-03"
    parse = mock.requests[0]
    assert parse.headers["api-subscription-key"] == "test-key"
    assert b"%PDF" in parse.content and b"bill.pdf" in parse.content
    assert b"sarvam-vision-v1" in parse.content
    assert mock.status_polls == 2


def test_transcribe_uses_saaras_v4_with_autodetect():
    svc, mock = make()
    text, lang = asyncio.run(svc.transcribe(b"audio", "q.webm"))
    assert (text, lang) == ("ఎప్పటిలోగా?", "te-IN")
    body = mock.requests[0].content
    assert b"saaras:v4" in body and b"unknown" in body


def test_translate_uses_mayura_and_skips_same_language():
    svc, mock = make()
    assert asyncio.run(svc.translate("Hello", "en-IN")) == "Hello"
    assert mock.requests == []
    out = asyncio.run(svc.translate("Pay by Friday.", "te-IN"))
    assert out == "T:Pay by Friday."
    body = json.loads(mock.requests[0].content)
    assert body["model"] == "mayura:v1" and body["target_language_code"] == "te-IN"
    assert body["mode"] == "classic-colloquial"


def test_translate_falls_back_when_style_is_refused(monkeypatch):
    monkeypatch.setenv("KAAGAZ_TRANSLATE_MODE", "formal")
    svc, mock = make()
    mock.reject_mode = "formal"
    assert asyncio.run(svc.translate("Pay.", "od-IN")) == "T:Pay."
    modes = [json.loads(r.content)["mode"] for r in mock.requests]
    assert modes == ["formal", "modern-colloquial"]


def test_speak_uses_bulbul_v4_persona_and_falls_back_to_v3():
    svc, mock = make()
    assert asyncio.run(svc.speak("నమస్తే", "te-IN")) == b"MP3"
    body = json.loads(mock.requests[0].content)
    assert body["model"] == "bulbul:v4-flash"
    assert body["speaker"] == "kavitha_te_conversation"
    assert body["output_audio_codec"] == "mp3"

    svc, mock = make()
    mock.reject_v4_speaker = True
    assert asyncio.run(svc.speak("నమస్తే", "te-IN")) == b"MP3"
    assert json.loads(mock.requests[-1].content)["model"] == "bulbul:v3"


def test_summarize_requests_structured_output():
    svc, mock = make()
    card = asyncio.run(svc.summarize("Electricity Bill\nDue Date: 2027-01-03"))
    assert card["due_date"] == "2027-01-03"
    body = json.loads(mock.requests[0].content)
    assert body["model"] == "sarvam-105b"
    assert body["response_format"]["type"] == "json_schema"


def test_tts_model_and_voice_can_be_switched_by_env(monkeypatch):
    monkeypatch.setenv("KAAGAZ_TTS_MODEL", "preview-model")
    monkeypatch.setenv("KAAGAZ_TTS_SPEAKER", "preview-voice")
    svc, mock = make()
    asyncio.run(svc.speak("hello", "en-IN"))
    body = json.loads(mock.requests[0].content)
    assert body["model"] == "preview-model" and body["speaker"] == "preview-voice"
