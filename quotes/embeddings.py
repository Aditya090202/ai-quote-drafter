"""Text -> vector. YOU build this on Day 1 (docs/PLAN.md, D1-1).

from quotes.embeddings import embed
vec = embed("Mulch 6 beds")   # list[float], len == settings.EMBEDDING_DIM (1536)
"""

from collections.abc import Sequence


def embed_many(texts: Sequence[str]) -> list[list[float]]:
    # TODO(D1-1) pick the backend from settings.EMBEDDING_BACKEND:
    #   "openai":  OpenAI().embeddings.create(model=settings.EMBEDDING_MODEL, input=batch)
    #              batch the input (e.g. 100 texts per call); keep results in input order
    #              (each item in resp.data has an .index).
    #   "hashing": an offline, deterministic vector so tests and CI never call OpenAI.
    #              One way: tokenize, hash each token into one of 1536 buckets, L2-normalize.
    #   Question for your README: what does the hashing backend capture that real embeddings
    #   don't, and the other way round? ("prune 6 bushes" vs "trim 6 shrubs")
    raise NotImplementedError("TODO(D1-1)")


def embed(text: str) -> list[float]:
    return embed_many([text])[0]
