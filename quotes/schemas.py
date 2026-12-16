"""The model's output type. YOU design this on Day 1 (D1-4).

Rule: the model chooses, code computes. Nothing in here may carry a price, unit price or
total, so the model has nowhere to put an invented number.
"""

from pydantic import BaseModel  # noqa: F401  (you'll need it)

# TODO(D1-4) define:
#   DraftLineItem: price_item_code (must be a code from the price book), description,
#                  quantity (> 0, in the item's unit)
#   QuoteDraft:    line_items (at least 1), assumptions[], questions[] (for the customer when
#                  a detail is missing), confidence (0..1)
#   Use Field(description=...) on every field: PydanticAI sends these to the model as part
#   of the JSON schema, so they double as prompt instructions.
#   Question: why is quantity a float here but a Decimal everywhere else?
