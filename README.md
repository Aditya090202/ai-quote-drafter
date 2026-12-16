# AI Quote Drafter

An owner pastes a job request ("Mulch 6 beds and trim 10 shrubs"). The service retrieves similar
past quotes for that business, drafts an itemized quote with PydanticAI, prices it from the
business's price book **in code**, and lets the owner edit and accept it. Accepting writes a
`QuoteAccepted` event to a transactional outbox.

> Status: scaffold. The data model and seed data are in place; retrieval, the agent, pricing,
> the API, evals and the UI are still to be built (see the checklist below).

## Stack

Python 3.12 · Django 6 + DRF · PostgreSQL + pgvector · PydanticAI + OpenAI · HTMX · pytest ·
ruff · Docker Compose · GitHub Actions

## Run it

```bash
cp .env.example .env              # add OPENAI_API_KEY when you need the model
docker compose up -d db           # Postgres 17 + pgvector on :5432
uv sync
uv run python manage.py migrate
uv run python manage.py load_seed # 3 businesses, price books, 120 past quotes
uv run python manage.py runserver
curl localhost:8000/healthz       # {"status": "ok", "pgvector": "..."}
uv run pytest
```

Or run everything in containers with `docker compose up --build`.

## What's here

| Path | What |
|---|---|
| `config/settings.py` | All config comes from env (see `.env.example`), including AI settings: `QUOTE_MODEL`, `EMBEDDING_*`, `RETRIEVAL_K`, `LOW_CONFIDENCE_THRESHOLD`, model prices |
| `quotes/models.py` | `Business`, `PriceItem` (price book), `PastQuote` (+ 1536-d `embedding`, HNSW cosine index), `PastQuoteLine`, `Quote`, `QuoteLine`, `OutboxEvent` |
| `quotes/migrations/0001_initial.py` | Creates the `vector` extension, then the tables |
| `quotes/seed_gen.py` | Deterministic synthetic data generator (see "Seed data") |
| `quotes/management/commands/` | `generate_seed`, `load_seed` |
| `seed/*.json` | Committed seed: `businesses.json`, `past_quotes.json` (library), `holdout.json` (30 eval cases, never loaded into the library) |
| `tests/` | Smoke tests: health check, seed is fresh, seed totals match price books, holdout is disjoint, load is idempotent |
| `.github/workflows/ci.yml` | ruff, format check, missing-migration check, pytest against a pgvector service |

## Seed data

There are 3 businesses with 50 quotes each. 40 per business go in the retrieval library and 10
are held out. Each business has **pricing habits that never appear in the job text** and can only
be learned from its past quotes:

- **Green Acres Landscaping** adds a flat `HAUL_AWAY` when trimming 8+ shrubs or doing leaf
  cleanup, and quotes leaf cleanup in hours ("half a day" = 4).
- **Brightline Painting** adds `PREP_HOUR = ceil(painted sq ft / 250)`, adds primer on a color
  change, and measures a room as `2 × (L + W) × 8` sq ft of wall.
- **FlowRight Plumbing** always adds `TRIP_FEE`, bills 1 `LABOR_HOUR` per fixture (3 for a water
  heater, minimum 1), and adds one `PARTS_KIT` per faucet or toilet.

The ground truth is synthetic. Evals measure whether the model picks up a business's habits from
retrieved examples, not real-world pricing accuracy.

## Build checklist

- [ ] Embeddings: `embed(text)` (OpenAI `text-embedding-3-small`, plus an offline backend for tests/CI) and an `embed_past_quotes` command
- [ ] Retrieval: top-k `PastQuote`s for the same business + trade by cosine distance
- [ ] Agent: PydanticAI agent with a typed `QuoteDraft` output (codes, quantities, assumptions, questions, confidence) and an output validator that rejects unknown codes
- [ ] Pricing guardrail: unit prices from `PriceItem`, `Decimal` totals in code
- [ ] Services + DRF: `POST /api/quotes/draft`, `PATCH /api/quotes/{id}`, `POST /api/quotes/{id}/accept`
- [ ] Accept writes `QuoteAccepted` to `OutboxEvent` in the same transaction (idempotent)
- [ ] Evals on `seed/holdout.json`: line-item F1, % totals within 15%, valid-output rate, cost, p50/p95 latency, with k=5 vs k=0
- [ ] HTMX page: paste → review → edit → accept
- [ ] README: architecture diagram, eval table, tradeoffs, demo video
