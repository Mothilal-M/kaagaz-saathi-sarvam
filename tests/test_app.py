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
    assert fake.calls[:2] == ["read_document", "summarize"]
    assert fake.calls[-1] == "speak" and "translate" in fake.calls
    # the whole card and the screen words come back in Telugu too
    assert data["card_local"]["document_type"].startswith("[Telugu]")
    assert len(data["card_local"]["actions"]) == 2
    assert len(data["card_local"]["warnings"]) == 2
    assert set(data["labels"]) >= {"to_pay", "last_date", "what_to_do", "safety_high"}
    assert len(data["questions"]) == 4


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


def test_read_first_then_explain_in_two_languages():
    client, fake = make_client()
    read = client.post("/api/sample", data={"language": "hi-IN", "explain": "false"}).json()
    assert "summary_local" not in read and "audio_b64" not in read
    assert fake.calls == ["read_document", "summarize"]
    doc_id = read["doc_id"]
    te = client.post(f"/api/documents/{doc_id}/explain", data={"language": "te-IN"}).json()
    assert te["language"] == "te-IN" and te["summary_local"].startswith("[Telugu]")
    en = client.post(f"/api/documents/{doc_id}/explain", data={"language": "en-IN"}).json()
    assert en["summary_local"] == en["summary_english"]
    assert en["labels"]["to_pay"] == "To pay"
    assert fake.calls.count("read_document") == 1  # the paper is read only once


def test_labels_are_cached_per_language():
    client, fake = make_client()
    first = client.get("/api/labels", params={"language": "ta-IN"}).json()
    count = fake.calls.count("translate")
    again = client.get("/api/labels", params={"language": "ta-IN"}).json()
    assert first == again and fake.calls.count("translate") == count


def test_translate_lines_falls_back_line_by_line():
    import asyncio

    from kaagaz.app import translate_lines

    class Joiner:
        def __init__(self):
            self.inputs = []

        async def translate(self, text, target, source="en-IN"):
            self.inputs.append(text)
            return "X " + text.replace("\n", " ")  # loses the line breaks

    svc = Joiner()
    out = asyncio.run(translate_lines(svc, ["One.", "Two.", "Three."], "hi-IN"))
    assert out == ["X One.", "X Two.", "X Three."]
    assert asyncio.run(translate_lines(svc, ["Same."], "en-IN")) == ["Same."]


def test_install_files_are_served():
    client, _ = make_client()
    assert client.get("/manifest.webmanifest").json()["name"] == "Kaagaz Saathi"
    assert "<svg" in client.get("/icon.svg").text


def test_explain_unknown_document_is_404():
    client, _ = make_client()
    assert client.post("/api/documents/nope/explain", data={"language": "hi-IN"}).status_code == 404


def test_spoken_summary_reads_naturally():
    text = spoken_summary({"document_type": "Electricity bill", "from_whom": "Demo Power"})
    assert text.startswith("This is an electricity bill from Demo Power.")
    assert spoken_summary({"document_type": "TDS notice"}).startswith("This is a TDS notice.")
