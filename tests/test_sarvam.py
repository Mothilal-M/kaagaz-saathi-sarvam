"""Unit tests for the Sarvam layer helpers (no network)."""

import io
import json
from types import SimpleNamespace

from PIL import Image

from kaagaz.sarvam import blocks_to_text, image_to_pdf, parse_summary, split_text


def test_split_text_respects_limit_and_keeps_all_words():
    text = "। ".join(f"वाक्य संख्या {i}" for i in range(300))
    chunks = split_text(text, 200)
    assert all(len(c) <= 200 for c in chunks)
    assert "".join(chunks).replace(" ", "") == text.replace(" ", "")


def test_split_text_handles_one_long_sentence():
    chunks = split_text("a" * 450, 200)
    assert [len(c) for c in chunks] == [200, 200, 50]


def test_image_to_pdf_makes_a_pdf():
    buf = io.BytesIO()
    Image.new("RGBA", (40, 30), "white").save(buf, format="PNG")
    pdf = image_to_pdf(buf.getvalue())
    assert pdf.startswith(b"%PDF")


def test_blocks_to_text_uses_reading_order():
    block = lambda t, o: SimpleNamespace(text=t, reading_order=o)  # noqa: E731
    results = SimpleNamespace(
        documents=[SimpleNamespace(pages=[SimpleNamespace(blocks=[block("second", 2), block("first", 1), block(" ", 3)])])]
    )
    assert blocks_to_text(results) == "first\nsecond"


def test_parse_summary_fills_missing_and_fixes_scam_risk():
    raw = "```json\n" + json.dumps({"document_type": "Bill", "actions": ["Pay"], "scam_risk": "??"}) + "\n```"
    card = parse_summary(raw)
    assert card["document_type"] == "Bill"
    assert card["warnings"] == []
    assert card["due_date"] is None
    assert card["scam_risk"] == "low"
