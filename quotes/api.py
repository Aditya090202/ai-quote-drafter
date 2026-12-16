"""DRF endpoints. YOU build them on Day 2. Wire them up in quotes/urls.py."""

# TODO(D2-1) POST /api/quotes/draft  {business_id, job_text}
#   validate with a serializer (job_text non-empty, max ~2,000 chars; business exists)
#   -> services.draft_quote -> 201 with the quote, its lines and source quote ids
#   400 bad input, 404 unknown business, 502 model failed, 504 model timeout

# TODO(D2-1) GET /api/quotes/{id} -> 200 / 404

# TODO(D2-2) PATCH /api/quotes/{id}  {line_items: [{price_item_code, quantity, description?}]}
#   -> services.update_quote -> 200; 409 if the quote is already accepted; 400 unknown code

# TODO(D2-3) POST /api/quotes/{id}/accept -> services.accept_quote -> 200 (also on a repeat)
