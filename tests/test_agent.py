"""The 10xGraph agent runs its tool loop against a mock Sarvam chat endpoint."""

import asyncio
import json

import httpx

from kaagaz.agent import ask, build_graph, days_until, search_document, KaagazState
from kaagaz.sarvam import SAMPLE_TEXT


def _reply(message, finish):
    return {
        "id": "x", "object": "chat.completion", "created": 1, "model": "sarvam-105b",
        "choices": [{"index": 0, "finish_reason": finish, "message": message}],
        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
    }


def test_agent_calls_tool_then_answers_in_users_language():
    requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append((request, json.loads(request.content)))
        if len(requests) == 1:
            call = {"id": "c1", "type": "function", "function": {
                "name": "search_document", "arguments": json.dumps({"query": "due date"})}}
            return httpx.Response(200, json=_reply(
                {"role": "assistant", "content": None, "tool_calls": [call]}, "tool_calls"))
        return httpx.Response(200, json=_reply(
            {"role": "assistant", "content": "జనవరి 3 లోపు కట్టాలి."}, "stop"))

    graph = build_graph(httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    answer = asyncio.run(ask(graph, thread_id="t1", question="ఎప్పటిలోగా కట్టాలి?",
                             document_text=SAMPLE_TEXT, language_name="Telugu"))
    assert answer == "జనవరి 3 లోపు కట్టాలి."
    assert len(requests) == 2

    first_req, first = requests[0]
    assert str(first_req.url) == "https://api.sarvam.ai/v2/chat/completions"
    assert "api-subscription-key" in first_req.headers
    assert first["model"] == "sarvam-105b"
    assert "Answer in Telugu" in first["messages"][0]["content"]
    assert any("Due Date: 2027-01-03" in (m.get("content") or "") for m in first["messages"])
    assert {t["function"]["name"] for t in first["tools"]} == {"search_document", "days_until"}

    _, second = requests[1]
    tool_msgs = [m for m in second["messages"] if m["role"] == "tool"]
    assert "Due Date: 2027-01-03" in tool_msgs[0]["content"]


def test_search_document_ranks_matching_lines():
    state = KaagazState(document_text=SAMPLE_TEXT)
    out = search_document("late fee", state)
    assert "late fee Rs 25" in out


def test_days_until_handles_bad_and_past_dates():
    assert "not a date" in days_until("soon")
    assert "has passed" in days_until("2000-01-01")
    assert "days left" in days_until("2999-01-01")
