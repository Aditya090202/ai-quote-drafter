import uuid

from django.db import models
from pgvector.django import HnswIndex, VectorField

EMBEDDING_DIM = 1536


class Trade(models.TextChoices):
    LANDSCAPING = "landscaping"
    PAINTING = "painting"
    PLUMBING = "plumbing"


class Business(models.Model):
    name = models.CharField(max_length=200, unique=True)
    trade = models.CharField(max_length=32, choices=Trade.choices)

    class Meta:
        verbose_name_plural = "businesses"

    def __str__(self) -> str:
        return self.name


class PriceItem(models.Model):
    """One row of a business's price book. The only source of prices in the system."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="price_items")
    code = models.CharField(max_length=64)
    name = models.CharField(max_length=200)
    unit = models.CharField(max_length=32)  # "bed", "shrub", "sq ft", "hour", "each", "flat"
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["business", "code"], name="uniq_price_item_code")
        ]
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} ({self.unit} @ {self.unit_price})"


class PastQuote(models.Model):
    """An accepted quote from the business's history: the retrieval library."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="past_quotes")
    trade = models.CharField(max_length=32, choices=Trade.choices)
    external_id = models.CharField(max_length=64, unique=True)
    job_text = models.TextField()
    total = models.DecimalField(max_digits=12, decimal_places=2)
    embedding = VectorField(dimensions=EMBEDDING_DIM, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["business", "trade"]),
            HnswIndex(
                name="pastquote_embedding_hnsw",
                fields=["embedding"],
                m=16,
                ef_construction=64,
                opclasses=["vector_cosine_ops"],
            ),
        ]

    def __str__(self) -> str:
        return f"{self.external_id}: {self.job_text[:60]}"


class PastQuoteLine(models.Model):
    past_quote = models.ForeignKey(PastQuote, on_delete=models.CASCADE, related_name="lines")
    price_item = models.ForeignKey(PriceItem, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)


class QuoteStatus(models.TextChoices):
    DRAFT = "draft"
    NEEDS_REVIEW = "needs_review"
    ACCEPTED = "accepted"


class Quote(models.Model):
    """A quote drafted by the model and edited/approved by the owner."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="quotes")
    job_text = models.TextField()
    status = models.CharField(max_length=16, choices=QuoteStatus.choices, default=QuoteStatus.DRAFT)
    confidence = models.FloatField()
    assumptions = models.JSONField(default=list)
    questions = models.JSONField(default=list)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    source_quotes = models.ManyToManyField(PastQuote, blank=True, related_name="+")
    # Observability for every draft.
    model_name = models.CharField(max_length=100)
    input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    cost_usd = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    latency_ms = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Quote {self.pk} ({self.status}) {self.total}"


class QuoteLine(models.Model):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name="lines")
    price_item = models.ForeignKey(PriceItem, on_delete=models.PROTECT)
    description = models.CharField(max_length=300)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]


class OutboxEvent(models.Model):
    """Transactional outbox, same shape as the order pipeline's `outbox` table.

    Written in the same DB transaction as the state change it describes. A relay (stretch goal)
    publishes rows where sent_at IS NULL to `topic` with `key`, then sets sent_at. `id` is the
    envelope's event_id, which consumers use for idempotency (processed_events in the pipeline).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)  # = event_id
    topic = models.CharField(max_length=128)  # e.g. "quotes.accepted"
    key = models.CharField(max_length=128)  # partition key, e.g. business id
    event_type = models.CharField(max_length=64)  # e.g. "quote.accepted"
    aggregate_id = models.CharField(max_length=64)  # quote id, for lookups and tests
    payload = models.JSONField()  # the full envelope: {event_id, type, occurred_at, data}
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(
                fields=["created_at"],
                name="outbox_unsent_idx",
                condition=models.Q(sent_at__isnull=True),
            )
        ]
