# Resources, by step

Read only what the current step needs.

## Embeddings and pgvector (D1-1 to D1-3)
- OpenAI embeddings guide (models, batching, dimensions): https://platform.openai.com/docs/guides/embeddings
- pgvector: distance operators, HNSW vs IVFFlat, `vector_cosine_ops`: https://github.com/pgvector/pgvector
- pgvector-python, Django section (`VectorField`, `CosineDistance`, `HnswIndex`): https://github.com/pgvector/pgvector-python#django
- Check the index is used: `EXPLAIN ANALYZE` on your query in `make psql`; https://www.postgresql.org/docs/current/using-explain.html

## PydanticAI (D1-4, D1-5)
- Agents (instructions, deps, `run` / `run_sync`, usage): https://ai.pydantic.dev/agents/
- Output (structured `output_type`, output validators, `ModelRetry`): https://ai.pydantic.dev/output/
- Dependencies (`deps_type`, `RunContext`): https://ai.pydantic.dev/dependencies/
- Testing (`TestModel`, `FunctionModel`, `agent.override`, blocking real requests): https://ai.pydantic.dev/testing/
- OpenAI models in PydanticAI: https://ai.pydantic.dev/models/openai/

## Money and Decimal (D1-6)
- Python `decimal` (quantize, `ROUND_HALF_UP`): https://docs.python.org/3/library/decimal.html

## Django, DRF and transactions (D2-1 to D2-3)
- DRF tutorial parts 1–3 (serializers, APIView): https://www.django-rest-framework.org/tutorial/1-serialization/
- DRF serializers (nested writes for PATCH lines): https://www.django-rest-framework.org/api-guide/serializers/
- Django transactions (`atomic`, `on_commit`): https://docs.djangoproject.com/en/stable/topics/db/transactions/
- `select_for_update`: https://docs.djangoproject.com/en/stable/ref/models/querysets/#select-for-update
- Transactional outbox (same pattern as your Go pipeline): https://microservices.io/patterns/data/transactional-outbox.html
- pytest-django (`db` fixture, `transaction=True` for the rollback test): https://pytest-django.readthedocs.io/

## Evals (D2-4, D2-5)
- Hamel Husain, "Your AI Product Needs Evals": https://hamel.dev/blog/posts/evals/
- Eugene Yan, task-specific LLM evals: https://eugeneyan.com/writing/evals/
- PydanticAI Evals (optional; a plain script is fine for this size): https://ai.pydantic.dev/evals/

## UI (D3-1)
- HTMX docs (`hx-post`, `hx-target`, `hx-swap`, `hx-indicator`): https://htmx.org/docs/
- Django + HTMX CSRF: send the token with `hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'` on `<body>`

## For the case study
- Jeff will want the *why*: be ready to defend "model chooses, code computes", retrieval scoped
  per business, the outbox, and what your eval numbers do and don't prove (synthetic data).
- *Designing Machine Learning Systems* (Chip Huyen), ch. 6 on offline evaluation, is optional
  background.
