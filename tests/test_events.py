import uuid
from datetime import datetime

from quotes.events import TYPE_QUOTE_ACCEPTED, new_envelope


def test_envelope_matches_pipeline_shape():
    env = new_envelope(TYPE_QUOTE_ACCEPTED, {"quote_id": 1})
    assert set(env) == {"event_id", "type", "occurred_at", "data"}
    uuid.UUID(env["event_id"])
    assert env["occurred_at"].endswith("Z")
    datetime.fromisoformat(env["occurred_at"].replace("Z", "+00:00"))
    assert env["type"] == "quote.accepted" and env["data"] == {"quote_id": 1}


def test_each_envelope_gets_a_fresh_event_id():
    assert new_envelope("x", {})["event_id"] != new_envelope("x", {})["event_id"]
