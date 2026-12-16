# ai-quote-drafter

An AI quote drafter for small home-service businesses. An owner pastes a job request
("Mulch 6 beds and trim 10 shrubs"). The service retrieves that business's most similar past
quotes, a PydanticAI agent drafts an itemized quote, and **code, not the model, prices it** from
the business's price book. The owner edits and accepts, and accepting writes a `quote.accepted`
event to a **transactional outbox** in the same transaction.

Getting a quote out of an LLM is the easy part. The point here is a quote an owner can trust:
**no invented prices, drafts that follow how *this* business quotes, and evals that prove it.**

```
 owner ──paste job──► HTMX page / DRF API
                          │
                          ▼
              embed(job text) ──► pgvector: top-5 past quotes (same business + trade)
                          │
                          ▼
              PydanticAI agent ──► QuoteDraft {codes, qty, assumptions, questions, confidence}
                          │          (unknown code → ModelRetry)
                          ▼
              apply_pricing: price book × qty, Decimal totals   ← the model never does math
                          │
                          ▼
              Postgres: quotes + lines ──owner edits (re-priced in code)──► accept
                                                                              │ one transaction
                                                         quote.status = accepted + outbox row
                                                                              │ stretch: relay
                                                              Redpanda quotes.accepted ► order pipeline

 evals: 30 held-out quotes × (k=5 vs k=0) ──► line F1, % totals within 15%, valid rate, $, p95
```

More detailed diagrams (sequence diagrams for draft and accept) are in [docs/FLOW.md](docs/FLOW.md).

## Quick start (10 minutes)

You need **Docker** (with Compose), **[uv](https://docs.astral.sh/uv/)**, and `make`.

```bash
git clone https://github.com/Aditya090202/ai-quote-drafter
cd ai-quote-drafter
cp .env.example .env   # paste OPENAI_API_KEY when you reach D1-1
make up                # Postgres 17 + pgvector
uv sync
make setup             # migrate + load 3 businesses, price books, 120 past quotes
make test              # 7 tests, offline
make run               # http://localhost:8000/healthz -> {"status": "ok", "pgvector": "..."}
```

Then open **http://localhost:8000/admin** (create a user with
`uv run python manage.py createsuperuser`) to browse the price books and past quotes.

That's the stack working. **Next: Day 1 in [docs/PLAN.md](docs/PLAN.md).**
For why the project exists and every decision behind it, see [docs/CONTEXT.md](docs/CONTEXT.md).

## Features

| # | Feature | What it does | Plan step | State |
|---|---|---|---|---|
| 1 | Data model | Businesses, price books, past quotes with embeddings, quotes, outbox | D1-0 | **ready** |
| 2 | Seed data | 3 businesses with hidden pricing habits, 120 library + 30 held-out quotes | D1-0 | **ready** |
| 3 | Event contract | `quote.accepted` envelope, same shape as the order pipeline's | – | **ready** |
| 4 | Embeddings | OpenAI `text-embedding-3-small`, plus an offline backend for tests/CI | D1-1, D1-2 | you |
| 5 | Retrieval (RAG) | Top-5 similar past quotes for the same business + trade, pgvector cosine | D1-3 | you |
| 6 | Structured output | Typed `QuoteDraft` with no price fields | D1-4 | you |
| 7 | Quote agent | PydanticAI agent, prompt from examples + price book, `ModelRetry` on bad codes | D1-5 | you |
| 8 | Pricing guardrail | Prices from the price book, `Decimal` totals in code | D1-6 | you |
| 9 | Draft API | `POST /api/quotes/draft`, `GET /api/quotes/{id}`; logs tokens, cost, latency | D2-1 | you |
| 10 | Owner edits | `PATCH /api/quotes/{id}`, re-priced in code | D2-2 | you |
| 11 | Accept + outbox | `POST /api/quotes/{id}/accept`, one transaction, idempotent | D2-3 | you |
| 12 | Evals | 30 held-out jobs, k=5 vs k=0: line F1, % within 15%, valid rate, cost, p95 | D2-4, D2-5 | you |
| 13 | Review page | HTMX: paste → review sources → edit → accept | D3-1 | you |
| 14 | Write-up + demo | README results, tradeoffs, 2-minute video | D3-2, D3-3 | you |

Each `TODO(D1-3)`-style comment in the code names its day and step in the plan.

## What's built vs. what you build

| Part | State |
|---|---|
| `docker-compose.yml`, `Dockerfile`, `Makefile`, CI, `.env.example` | ready |
| `quotes/models.py`, migration (with `CREATE EXTENSION vector`), admin | ready |
| `quotes/seed_gen.py`, `seed/*.json`, `generate_seed` / `load_seed` commands (tested) | ready |
| `quotes/events.py`: envelope, topic, event type (tested) | ready |
| `quotes/embeddings.py`, `embed_past_quotes`, `quotes/retrieval.py` | **you: Day 1** |
| `quotes/schemas.py`, `quotes/agent.py`, `quotes/pricing.py` | **you: Day 1** |
| `quotes/services.py`, `quotes/api.py`, `quotes/urls.py` | **you: Day 2** |
| `run_evals` command, `evals/results/` | **you: Day 2** |
| `quotes/templates/quotes/index.html` + views | **you: Day 3** |

## Seed data and its honest caveat

There are 3 businesses with 50 quotes each: 40 go in the retrieval library and 10 are held
out. Each business has **pricing habits that never appear in the job text**, so the model can
only learn them from retrieved past quotes:

- **Green Acres Landscaping** adds a flat `HAUL_AWAY` for 8+ shrubs or any leaf cleanup, and
  quotes leaf cleanup in hours ("half a day" = 4).
- **Brightline Painting** adds `PREP_HOUR = ceil(painted sq ft / 250)`, primes on a color
  change, and measures a room's walls as `2 × (L + W) × 8` sq ft.
- **FlowRight Plumbing** always adds `TRIP_FEE`, bills 1 `LABOR_HOUR` per fixture (3 for a
  water heater, minimum 1), and adds a `PARTS_KIT` per faucet or toilet.

The data is synthetic and generated deterministically, so evals are reproducible and the
ground truth is exact. The evals measure whether the model picks up *a business's* habits from
retrieved examples, not real-world pricing accuracy.

## Guardrails

These keep the scope small enough to finish:
- **The model chooses, code computes.** No price, unit price or total ever comes from the model.
- **The owner approves every quote.** Nothing is sent to a customer automatically.
- **Tests never call OpenAI.** `TestModel`/`FunctionModel` and the hashing embedder; CI needs no key.
- **About $1 to run.** Only evals and manual drafts call OpenAI; everything else is local.
- **One page, no JS build.** HTMX; the AI and the evals are the point.
- **Not coupled to the order pipeline yet.** The outbox and envelope match it, and the relay is a stretch goal.
- **Every day ends shippable:** tests pass and the README is updated. If time runs short, cut
  stretch goals, not the definition of done.
- **After Day 3, stop.**

## Learn as you go

[docs/RESOURCES.md](docs/RESOURCES.md) lists the docs for each step: pgvector, PydanticAI
(output validators, `TestModel`), DRF, Django transactions and `select_for_update`, the outbox
pattern, evals and HTMX.

## Results (fill in as you go)

| Run | Line-item F1 | Totals within 15% | Valid output | Cost / quote | p50 / p95 latency |
|---|---|---|---|---|---|
| k=5 (retrieval) | `[ ]` | `[ ]` | `[ ]` | `$[ ]` | `[ ] / [ ] ms` |
| k=0 (no retrieval) | `[ ]` | `[ ]` | `[ ]` | `$[ ]` | `[ ] / [ ] ms` |

- Model: `[QUOTE_MODEL]`, embeddings: `text-embedding-3-small`
- Demo video: `[link]`

## Resume bullets (only measured numbers)

**AI Quote Drafter** | Python, Django/DRF, PostgreSQL/pgvector, PydanticAI, OpenAI
- Built an AI assistant that drafts itemized quotes for home-service businesses by retrieving
  similar past quotes with pgvector, with prices pulled from a price book and totals computed
  in code so the model never does the math
- Built an eval harness on 30 held-out jobs: `[X]`% of drafted totals landed within 15% of the
  real quote, up from `[Y]`% without retrieval, at `$[Z]` per quote
- Published accepted quotes as events through a transactional outbox, so no accepted quote is
  lost between services
