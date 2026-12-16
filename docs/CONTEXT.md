# Project context

Everything a new session (or a future you) needs to pick this project up without the
conversation that started it. Last updated 2026-12-16.

For **what to build next**, see [PLAN.md](PLAN.md). For **where to learn each step**, see
[RESOURCES.md](RESOURCES.md). For **how the pieces connect**, see [FLOW.md](FLOW.md).

## 1. Why this project exists

Aditya has an interview at **TopLine Pro**: a 45-minute case study with pseudocode, run by
the hiring manager. TopLine Pro is a Series B gen AI startup for small home-service businesses
(landscaping, painting, plumbing). Its assistant, Sidekick, already drafts quotes from each
business's own past quotes.

His resume is strong on Python REST APIs (FastAPI, SQLAlchemy), PostgreSQL, Redis, AWS,
Docker and CI/CD, but has **no shipped gen AI project**. TopLine Pro's AI posts ask for
exactly that: RAG and embeddings, vector DBs, structured output (PydanticAI), prompt
engineering, and evaluation. This project closes that gap in their own domain, and gives him a
system he has actually built to sketch in the case study.

**Lesson carried over from the order pipeline:** tight scope and a fixed finish line. Three
days, then stop.

## 2. What it is

1. An owner pastes a job request: "Mulch 6 beds and trim 10 shrubs".
2. The service **embeds** it and **retrieves** the 5 most similar past quotes from *that
   business* (pgvector).
3. A **PydanticAI agent** returns a typed `QuoteDraft`: price-book codes, quantities,
   assumptions, questions for the customer, and a confidence score.
4. **Code prices it**: unit prices from the price book, `Decimal` totals. The model never does
   the math.
5. The owner **edits** and **accepts**. Accepting writes a `quote.accepted` event to a
   **transactional outbox** in the same DB transaction.
6. **Evals** on 30 held-out quotes measure how much retrieval helps, at what cost.

**The claims it must back with numbers:** (a) retrieval makes drafts match how each business
actually quotes, (b) no price or total is ever invented, (c) no accepted quote is lost.

| Risk | Fix | Plan step |
|---|---|---|
| The model invents a price or adds wrong | No price fields in the output type; `apply_pricing` in code | D1-4, D1-6 |
| The model uses an item the business doesn't sell | Output validator → `ModelRetry`; `apply_pricing` rejects again | D1-5, D1-6 |
| The model quotes generically, ignoring this business's habits | Retrieval scoped to the business; measured k=5 vs k=0 | D1-3, D2-5 |
| Accepted, but the downstream job/invoice is never created | Outbox row in the same transaction as the status change | D2-3 |
| Double-click on Accept emits two events | `select_for_update` + "already accepted" check | D2-3 |
| A bad draft goes straight to a customer | Owner approves every quote; low confidence → `needs_review` | D2-1, D3-1 |

## 3. Decisions made (and why)

| Decision | Why |
|---|---|
| **Django + DRF**, not FastAPI | Matches TopLine Pro's stack; FastAPI is already on the resume; free admin for price books |
| **pgvector** in Postgres, not a separate vector DB | The quotes already live in Postgres; filter by business and rank by vector in one query |
| **PydanticAI + OpenAI** | Both named in their job posts; typed output and validators fit the guardrail |
| **Model chooses, code computes** | One wrong price and an owner stops trusting the tool |
| **HTMX**, one page | About 2 hours, no JS build; the AI and evals are the point |
| **Deterministic synthetic seed**, committed | Reproducible evals, no API key needed, exact ground truth. The caveat is stated in the README |
| **Hidden per-business habits** in the seed | Without them retrieval can't be shown to matter |
| **Offline hashing embeddings** for tests/CI | CI never calls OpenAI; also a lexical baseline |
| **Outbox shaped like the pipeline's** (`topic`, `key`, `sent_at`, envelope) | A relay can later publish to Redpanda unchanged |
| **Not coupled to the order pipeline yet** | The pipeline is mid–Weekend 1; a 3-day deadline can't depend on it |
| **He writes the core himself** | Learning plus interview ownership. Assistants explain and review (see CLAUDE.md) |

## 4. Current state

**Built and committed (scaffold):**
- Django 6 + DRF project, settings from env (`.env.example`), `/healthz` reports pgvector.
- `quotes/models.py`: `Business`, `PriceItem`, `PastQuote` (1536-d embedding, HNSW cosine
  index), `PastQuoteLine`, `Quote`, `QuoteLine`, `OutboxEvent`. Admin for all of them.
- Migration `0001` creates the `vector` extension, then the tables.
- `quotes/seed_gen.py` + `seed/*.json`: 3 businesses, 120 library quotes, 30 held out.
- `quotes/events.py`: envelope, topic and type for `quote.accepted` (tested).
- Stubs with `TODO(Dn-n)`: `embeddings.py`, `retrieval.py`, `schemas.py`, `agent.py`,
  `pricing.py`, `services.py`, `api.py`, `templates/quotes/index.html`, and the
  `embed_past_quotes` and `run_evals` commands.
- Makefile, Docker Compose, Dockerfile, CI (ruff, format, migration check, pytest on pgvector).

**Verified:** `make test lint` passes locally (7 tests).

**Next step:** PLAN.md D1-0b, then D1-1.

## 5. Reference

**Ports:** 5432 Postgres (`postgres`/`postgres`, db `quotes`) · 8000 Django.

**Endpoints (to build):**

| Method | Path | Returns |
|---|---|---|
| GET | `/healthz` | `{"status": "ok", "pgvector": "<version>"}` (built) |
| POST | `/api/quotes/draft` | 201 quote + lines + source quote ids |
| GET | `/api/quotes/{id}` | 200 quote |
| PATCH | `/api/quotes/{id}` | 200 re-priced quote; 409 if accepted |
| POST | `/api/quotes/{id}/accept` | 200, idempotent |
| GET | `/` | the HTMX page |

**Event:** topic `quotes.accepted`, key = business id, type `quote.accepted`, envelope
`{event_id, type, occurred_at, data}`; `data` is `QuoteAccepted` in `quotes/events.py`.

**Seed businesses (fresh DB ids):** 1 Green Acres Landscaping · 2 Brightline Painting ·
3 FlowRight Plumbing.

**Environment** (`.env`, git-ignored): `OPENAI_API_KEY`, `QUOTE_MODEL`
(`openai:gpt-5.4-mini`), `EMBEDDING_BACKEND` (`openai` | `hashing`), `EMBEDDING_MODEL`,
`MODEL_PRICE_INPUT_PER_M`, `MODEL_PRICE_OUTPUT_PER_M`, `RETRIEVAL_K` (5),
`LOW_CONFIDENCE_THRESHOLD` (0.6), `POSTGRES_*`.

**Make targets:** `up`, `down`, `reset`, `setup` (= `migrate seed`), `embed`, `run`, `evals`,
`psql`, `shell`, `test`, `lint`, `fmt`.

## 6. Gotchas

- **Embeddings from two backends don't mix.** If you switch `EMBEDDING_BACKEND`, run
  `embed_past_quotes --all`, or queries compare vectors from different spaces.
- **Never load `seed/holdout.json` into the library.** If a held-out quote can be retrieved,
  the eval is measuring lookup, not drafting.
- `generate_seed` is deterministic; `tests/test_scaffold.py` fails if `seed/*.json` drifts
  from the generator. Change both together.
- **Money is `Decimal`**, never float. The model's quantity is a float (JSON schema), so convert
  at the boundary in `apply_pricing`.
- gpt-5.x models are reasoning models: they may reject `temperature`, and latency is higher
  than you'd guess. Set a timeout.
- Tests must not call OpenAI: `agent.override(model=TestModel())` and
  `EMBEDDING_BACKEND=hashing` (`make test` sets it).
- `docker compose down -v` deletes the database; `make reset` rebuilds and reseeds it.
- Never commit `.env` or keys.

## 7. When it's done

1. Fill the measured numbers into the resume bullets in the README (only numbers you measured).
2. Add Django/DRF, pgvector, PydanticAI, RAG and LLM evals to the skills section, citing
   this project.
3. Go back to the order pipeline's Weekend 1.

## 8. Links

- Notion: "Event-Driven Order Pipeline in Go (Kafka)" and the TopLine Pro interview plan doc
- Order pipeline repo: https://github.com/Aditya090202/event-driven-order-pipeline
- TopLine Pro: https://www.toplinepro.com/
