"""Similar past quotes. YOU build this on Day 1 (D1-3)."""

from .models import Business, PastQuote


def similar_quotes(business: Business, query_vec: list[float], k: int = 5) -> list[PastQuote]:
    # TODO(D1-3) top-k PastQuotes by cosine distance:
    #   - filter to THIS business and its trade (a painter's habits must never leak into
    #     a plumber's quote), and skip rows with no embedding
    #   - pgvector.django.CosineDistance("embedding", query_vec), order by it, slice [:k]
    #   - prefetch lines + price items: the agent prompt needs them
    #   - k <= 0 returns [] (that's the "no retrieval" eval baseline)
    #   The HNSW index (vector_cosine_ops) is already in the migration. Bonus: run
    #   EXPLAIN on the query and check it uses the index.
    raise NotImplementedError("TODO(D1-3)")
