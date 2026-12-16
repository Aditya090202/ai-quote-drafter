"""Events this service publishes, in the same envelope as the order pipeline's internal/events.

Envelope: {event_id (uuid), type, occurred_at (RFC 3339, UTC), data}. The envelope's event_id is
also the OutboxEvent primary key, so a consumer can dedupe redelivered events by event_id
(the pipeline's processed_events table does exactly that).

Accepted quotes go to topic `quotes.accepted`, keyed by business id, so one business's events
stay in order.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any, TypedDict

TOPIC_QUOTES_ACCEPTED = "quotes.accepted"
TYPE_QUOTE_ACCEPTED = "quote.accepted"


class QuoteAcceptedLine(TypedDict):
    price_item_code: str
    description: str
    quantity: str  # Decimal as string: never float for money or quantities
    unit_price: str
    line_total: str


class QuoteAccepted(TypedDict):
    """`data` of a quote.accepted event. Treat as v1: add fields, never rename or remove."""

    quote_id: int
    business_id: int
    job_text: str
    currency: str  # "USD"
    line_items: list[QuoteAcceptedLine]
    total: str
    accepted_at: str


class Envelope(TypedDict):
    event_id: str
    type: str
    occurred_at: str
    data: dict[str, Any]


def new_envelope(event_type: str, data: dict[str, Any]) -> Envelope:
    """Wrap data in an envelope with a fresh event_id (mirrors events.New in the Go pipeline)."""
    return {
        "event_id": str(uuid.uuid4()),
        "type": event_type,
        "occurred_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "data": data,
    }
