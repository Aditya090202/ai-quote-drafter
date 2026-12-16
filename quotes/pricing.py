"""The guardrail: prices from the price book, totals in code. YOU build this on Day 1 (D1-6)."""

from decimal import Decimal  # noqa: F401  (you'll need it)

# TODO(D1-6) apply_pricing(lines, price_book) -> (priced_lines, total)
#   - lines: (price_item_code, quantity, description) from the model or from an owner's edit
#   - price_book: {code: PriceItem} for ONE business
#   - unit_price comes from PriceItem.unit_price, never from the input
#   - Decimal everywhere; quantize quantities and line totals to 0.01 with ROUND_HALF_UP
#   - unknown code -> raise (the agent's validator should have caught it; this is the
#     second line of defence, and PATCH edits from the owner go through here too)
#   - quantity <= 0 -> raise
#   Tests to write first: 6 x MULCH_BED @ 85.00 = 510.00; 0.333 qty rounds to 0.33;
#   unknown code raises; total == sum(line totals).
