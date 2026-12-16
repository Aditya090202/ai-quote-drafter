"""Use cases. The API and the UI both call these. YOU build them on Day 2."""

# TODO(D2-1) draft_quote(business, job_text, k=settings.RETRIEVAL_K) -> Quote
#   embed -> similar_quotes -> agent.run -> apply_pricing -> save Quote + QuoteLines
#   - quote.source_quotes = the retrieved PastQuotes (the UI shows them as "based on")
#   - status = needs_review if confidence < settings.LOW_CONFIDENCE_THRESHOLD or there are
#     questions, else draft
#   - record model_name, input/output tokens (result.usage), latency_ms, and cost_usd if
#     MODEL_PRICE_*_PER_M are set
#   - model failure (retries exhausted, timeout) -> raise a DraftFailed error the API maps
#     to 502/504; nothing half-written in the DB
#   Split it: a pure generate_draft() that returns the draft + metrics without saving lets
#   the eval harness reuse it.

# TODO(D2-2) update_quote(quote, lines) -> Quote
#   replace the lines with the owner's edits, re-run apply_pricing, save. 409 if accepted.

# TODO(D2-3) accept_quote(quote_id) -> Quote
#   with transaction.atomic():
#       quote = Quote.objects.select_for_update().get(pk=quote_id)
#       if already accepted: return it, write NO second event (idempotent)
#       quote.status = accepted; quote.accepted_at = now; save
#       OutboxEvent.objects.create(id=envelope event_id, topic=TOPIC_QUOTES_ACCEPTED,
#           key=str(business_id), event_type=TYPE_QUOTE_ACCEPTED, aggregate_id=str(quote.id),
#           payload=new_envelope(TYPE_QUOTE_ACCEPTED, <QuoteAccepted data>))   # quotes/events.py
#   Why select_for_update: two accept clicks at once must not write two events.
#   Why the same transaction: if the process dies after commit, the event is already
#   saved; if it dies before, neither the status change nor the event exists.
