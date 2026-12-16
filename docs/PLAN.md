# Plan: three days, then stop

Tick the boxes as you go. Each day has a **done when** line: don't start the next day until
it's true. Day 3 is half build, half buffer: if Days 1–2 run long, cut D3 stretch, not the
definition of done.

Each `TODO(D1-3)`-style comment in the code names its day and step here.

## Day 1: retrieval and the agent (8–10 h)

- [x] **D1-0** `make up setup test` is green: Postgres + pgvector, 3 businesses, 120 past quotes
- [ ] **D1-0b** Read `quotes/seed_gen.py`'s docstring and write each business's hidden pricing
      habits on a sticky note. Those habits are what your evals test
- [ ] **D1-1** `quotes/embeddings.py`: `embed_many` with OpenAI `text-embedding-3-small`
      (batched, order kept), plus an offline `hashing` backend for tests and CI
- [ ] **D1-2** `embed_past_quotes` command fills `PastQuote.embedding`; safe to run twice
- [ ] **D1-3** `quotes/retrieval.py`: `similar_quotes(business, vec, k)` by cosine distance,
      scoped to one business and trade. Test: a mulch query returns Green Acres quotes only;
      `k=0` returns `[]`
- [ ] **D1-4** `quotes/schemas.py`: `QuoteDraft` / `DraftLineItem`, with **no price fields**
- [ ] **D1-5** `quotes/agent.py`: PydanticAI agent + prompt builder + output validator that
      raises `ModelRetry` on an unknown code. Tests use `TestModel` / `FunctionModel`
      (including one where the first answer has a bad code and the retry fixes it)
- [ ] **D1-6** `quotes/pricing.py`: `apply_pricing` with `Decimal`; tests first

**Done when:** in `make shell`, drafting "Mulch 6 beds and trim 10 shrubs" for Green Acres
returns valid codes from the real model, and `apply_pricing` turns it into a total that
equals the sum of qty × price-book price (`6×85 + 10×12 + 75 haul-away = 705.00`, if the
model learned the habit).

## Day 2: API, outbox, evals (8–10 h)

- [ ] **D2-1** `services.draft_quote` + `POST /api/quotes/draft` + `GET /api/quotes/{id}`:
      saves the quote, lines and source quotes; `needs_review` rule; logs tokens, cost and
      latency; model failure maps to 502/504 with nothing half-written
- [ ] **D2-2** `PATCH /api/quotes/{id}`: owner edits lines; pricing re-runs in code; 409 once
      accepted
- [ ] **D2-3** `POST /api/quotes/{id}/accept`: one transaction updates the quote **and**
      writes a `quote.accepted` outbox row (`quotes/events.py` envelope). Tests: one event
      per accept; a second accept writes nothing; a failure inside the transaction leaves
      neither the status change nor the event
- [ ] **D2-4** `run_evals` on `seed/holdout.json`: line-item F1, share of totals within 15%,
      valid-output rate, cost, p50/p95 latency
- [ ] **D2-5** Run it with `k=5` and `k=0`; save `evals/results/*.json` and the markdown table.
      Write two sentences on which business retrieval helped most, and why

**Done when:** this works end to end and the eval table exists:
```bash
curl -s -X POST localhost:8000/api/quotes/draft -H 'content-type: application/json' \
  -d '{"business_id": 1, "job_text": "Mulch 6 beds and trim 10 shrubs"}'
curl -s -X POST localhost:8000/api/quotes/<id>/accept
make psql   # select event_type, topic, payload->'data'->>'total' from quotes_outboxevent;
```

## Day 3: UI, write-up, demo (4–8 h, the rest is buffer)

- [ ] **D3-1** The HTMX page: paste → draft (with "based on" past quotes) → edit qty → accept
- [ ] **D3-2** README: architecture diagram, eval table, tradeoffs (why the model never prices,
      why synthetic data, what the hashing backend misses), what you'd do next
- [ ] **D3-3** 2-minute demo video: paste a job, show the sources, edit a line, accept, show the
      outbox row, end on the eval table
- [ ] **D3-4** Resume bullets with your measured numbers; rehearse drawing `draft_quote` and
      `accept_quote` as pseudocode in 5 minutes (that's the case-study format)

**Done when:** the README has the eval table and the video link. **Stop. Interview.**

## Stretch (only after Day 3)

- [ ] Evals in GitHub Actions on `workflow_dispatch`, failing if % within 15% drops
- [ ] Learn from edits: an accepted, owner-edited quote is added to the past-quote library
- [ ] Redis cache for query embeddings (their stack uses Redis); measure the latency saved
- [ ] Outbox relay to Redpanda topic `quotes.accepted`, consumed by the order pipeline
      (**only once the pipeline's Weekend 1 is done**). The envelope already matches
      `internal/events`
- [ ] Photo input with a vision model
