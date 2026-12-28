"""End-to-end tests of the API with the fake Sarvam backend (no key, no network)."""

import base64

from fastapi.testclient import TestClient

from kaagaz.app import create_app, reminder_ics, spoken_summary
from kaagaz.sarvam import FakeSarvam


def make_client():
    fake = FakeSarvam()
    return TestClient(create_app(services=fake)), fake


def test_health_reports_demo_mode_and_products():
    client, _ = make_client()
    data = client.get("/api/health").json()
    assert data["mode"] == "demo"
    assert data["sarvam_products"]["speech_to_text"] == "saaras:v4"
    assert data["sarvam_products"]["text_to_speech"] == "bulbul:v4-flash"


def test_languages_list_has_eleven():
    client, _ = make_client()
    langs = client.get("/api/languages").json()
    assert len(langs) == 11
    assert {"code": "te-IN", "name": "Telugu", "native": "తెలుగు"} in langs


def test_upload_reads_summarizes_translates_and_speaks():
    client, fake = make_client()
    r = client.post(
        "/api/documents",
        files={"file": ("bill.png", b"fake-image-bytes", "image/png")},
        data={"language": "te-IN"},
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["card"]["due_date"] == "2027-01-03"
    assert data["summary_local"].startswith("[Telugu]")
    assert base64.b64decode(data["audio_b64"])
    assert data["has_reminder"] is True
    assert fake.calls == ["read_document", "summarize", "translate", "speak"]


def test_sample_endpoint_works():
    client, _ = make_client()
    r = client.post("/api/sample", data={"language": "hi-IN"})
    assert r.status_code == 200
    assert r.json()["language"] == "hi-IN"


def test_voice_question_answers_in_detected_language():
    client, fake = make_client()
    doc_id = client.post("/api/sample", data={"language": "hi-IN"}).json()["doc_id"]
    r = client.post(
        f"/api/documents/{doc_id}/ask",
        data={"language": "hi-IN"},
        files={"audio": ("q.webm", b"x" * 3000, "audio/webm")},
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["detected_language"] == "te-IN"
    assert data["language"] == "te-IN"  # spoke Telugu, so the answer is Telugu
    assert "Telugu" in data["answer"]
    assert "transcribe" in fake.calls


def test_typed_question_and_custom_answerer():
    seen = {}

    async def answerer(**kwargs):
        seen.update(kwargs)
        return "Teen January tak."

    client = TestClient(create_app(services=FakeSarvam(), answerer=answerer))
    doc_id = client.post("/api/sample", data={"language": "hi-IN"}).json()["doc_id"]
    r = client.post(f"/api/documents/{doc_id}/ask", data={"language": "hi-IN", "text": "Kab tak?"})
    assert r.json()["answer"] == "Teen January tak."
    assert seen["language_name"] == "Hindi"
    assert "Due Date: 2027-01-03" in seen["document_text"]
    assert seen["thread_id"] == doc_id


def test_unknown_document_is_404():
    client, _ = make_client()
    r = client.post("/api/documents/nope/ask", data={"text": "hi"})
    assert r.status_code == 404


def test_empty_question_is_400():
    client, _ = make_client()
    doc_id = client.post("/api/sample", data={"language": "hi-IN"}).json()["doc_id"]
    r = client.post(f"/api/documents/{doc_id}/ask", data={"language": "hi-IN"})
    assert r.status_code == 400


def test_reminder_ics_is_day_before_due_date():
    client, _ = make_client()
    doc_id = client.post("/api/sample", data={"language": "hi-IN"}).json()["doc_id"]
    r = client.get(f"/api/documents/{doc_id}/reminder.ics")
    assert r.status_code == 200
    assert "DTSTART;VALUE=DATE:20270102" in r.text
    assert reminder_ics({"due_date": None}) is None


def test_spoken_summary_flags_scams():
    text = spoken_summary(
        {"document_type": "SMS notice", "one_line": "Asks for OTP.", "scam_risk": "high"}
    )
    assert "scam" in text.lower()
