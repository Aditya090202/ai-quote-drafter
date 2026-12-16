# How it all connects

The four flows: **setup** (once), **draft**, **edit and accept**, and **evals**. Each box
names the file you build it in and its plan step. GitHub renders these diagrams.

## The whole system

```mermaid
flowchart LR
    owner([Owner]) -->|paste job| ui["HTMX page<br/>templates/quotes/index.html · D3-1"]
    ui --> api["DRF API<br/>quotes/api.py · D2-1..3"]
    curl([curl]) --> api
    api --> svc["services.py<br/>draft · update · accept"]

    subgraph draft [Draft a quote]
      svc --> emb["embeddings.py · D1-1<br/>job text → 1536-d vector"]
      emb --> ret["retrieval.py · D1-3<br/>top-5 similar past quotes<br/>same business + trade"]
      ret --> agent["agent.py · D1-5<br/>PydanticAI → QuoteDraft<br/>codes + qty, no prices"]
      agent -->|unknown code| agent
      agent --> price["pricing.py · D1-6<br/>price book × qty<br/>Decimal totals"]
    end

    openai[(OpenAI<br/>embeddings + chat)]
    emb -.-> openai
    agent -.-> openai

    subgraph pg [PostgreSQL + pgvector]
      book[(price_items)]
      past[(past_quotes<br/>+ embedding HNSW)]
      quotes[(quotes + quote_lines)]
      outbox[(outbox_events)]
    end

    ret --> past
    price --> book
    price --> quotes
    svc -->|accept: one transaction| quotes
    svc -->|accept: one transaction| outbox
    outbox -. stretch: relay .-> topic[[Redpanda<br/>quotes.accepted]]
    topic -. stretch .-> pipeline[Order pipeline<br/>job + invoice]
```

## 1. Setup (once)

```mermaid
flowchart LR
    gen["generate_seed<br/>seed_gen.py (built)"] --> json[("seed/*.json<br/>committed")]
    json -->|make seed| lib[(price_items<br/>past_quotes: 120)]
    json -. never loaded .-> hold[("holdout.json: 30<br/>eval cases only")]
    lib -->|make embed · D1-2| vec[(past_quotes.embedding)]
```

## 2. Draft: `POST /api/quotes/draft`

```mermaid
sequenceDiagram
    autonumber
    actor O as Owner
    participant API as api.py
    participant S as services.draft_quote
    participant E as embeddings
    participant DB as Postgres/pgvector
    participant A as PydanticAI agent
    participant LLM as OpenAI
    participant P as pricing

    O->>API: {business_id, job_text}
    API->>S: validated input
    S->>E: embed(job_text)
    E->>LLM: text-embedding-3-small
    E-->>S: vector[1536]
    S->>DB: top-5 past quotes, same business + trade, by cosine distance
    DB-->>S: examples (lines + totals)
    S->>A: job + examples + price book (codes, units)
    A->>LLM: prompt + QuoteDraft JSON schema
    LLM-->>A: {line_items[code, qty], assumptions, questions, confidence}
    alt unknown code
        A->>LLM: ModelRetry("unknown code X")
        LLM-->>A: corrected draft
    end
    A-->>S: QuoteDraft (typed)
    S->>P: apply_pricing(lines, price book)
    P-->>S: unit prices + Decimal totals
    S->>DB: save Quote + lines + sources + tokens/cost/latency
    S-->>API: quote (draft or needs_review)
    API-->>O: 201
```

## 3. Edit and accept

```mermaid
sequenceDiagram
    autonumber
    actor O as Owner
    participant API as api.py
    participant S as services
    participant P as pricing
    participant DB as Postgres

    O->>API: PATCH /api/quotes/{id} (new qty)
    API->>S: update_quote
    S->>P: apply_pricing (same guardrail)
    S->>DB: replace lines, new total
    API-->>O: 200 (409 if already accepted)

    O->>API: POST /api/quotes/{id}/accept
    API->>S: accept_quote
    rect rgb(235, 245, 255)
    note over S,DB: ONE transaction
    S->>DB: SELECT ... FOR UPDATE (quote row)
    alt already accepted
        S-->>API: return as is, no new event
    else not accepted yet
        S->>DB: status = accepted
        S->>DB: INSERT outbox (quote.accepted envelope)
    end
    end
    API-->>O: 200
```

## 4. Evals: `make evals`

```mermaid
flowchart LR
    hold[(holdout.json<br/>30 cases)] --> loop{{for each case<br/>k = 5 and k = 0}}
    loop --> gd["generate_draft<br/>(no DB write)"]
    gd --> score["score vs. true quote<br/>line F1 · total within 15%<br/>valid output · cost · latency"]
    score --> out[("evals/results/*.json<br/>+ README table")]
```

## Why each guardrail sits where it does

| Where | Guards against | How |
|---|---|---|
| `schemas.py` | Invented prices | The output type has no price fields |
| Agent output validator | Items the business doesn't sell | `ModelRetry` with the valid codes |
| `pricing.py` | Bad math, bad edits | Prices from the book, `Decimal`, rejects unknown codes and qty ≤ 0 |
| Status rule | Shaky drafts reaching a customer | `needs_review` if confidence < 0.6 or open questions |
| Accept transaction | Lost or doubled events | Outbox row in the same transaction; row lock; idempotent |
