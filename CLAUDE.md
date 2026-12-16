# ai-quote-drafter

A learning and portfolio project for Aditya: an AI quote drafter (Django + pgvector +
PydanticAI) built for the TopLine Pro interview, where the model never invents a price.

**Start of a session: read `docs/CONTEXT.md`** (why the project exists, the decisions and their
reasons, current state, endpoints, gotchas). The plan is in `docs/PLAN.md`, the flow diagrams
are in `docs/FLOW.md`, resources are in `docs/RESOURCES.md`, and the guardrails are in
`README.md`. When a step is finished or a decision changes, update the "Current state" section
of `docs/CONTEXT.md` and tick the box in `docs/PLAN.md`.

- Aditya writes the core himself (every `TODO(Dn-n)`) to learn it and own it in the interview.
  When helping, explain and review; don't write whole TODO steps for him unless he asks.
- Keep scope small: one HTMX page, no JS build, 3 days, stretch goals only after Day 3.
- The model chooses, code computes: never add a price or total field to the model's output type.
- Tests never call OpenAI (`TestModel` / `FunctionModel`, `EMBEDDING_BACKEND=hashing`).
- Python 3.12, uv. Run `make lint` and `make test` before committing.
