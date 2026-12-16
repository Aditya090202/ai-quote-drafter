"""Smoke tests for the scaffold. Replace or extend as you build the core."""

import json
from decimal import Decimal
from pathlib import Path

from django.conf import settings

from quotes.models import Business, PastQuote, PriceItem
from quotes.seed_gen import generate

SEED = Path(settings.BASE_DIR) / "seed"


def test_healthz_reports_pgvector(client, db):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json()["pgvector"] is not None


def test_committed_seed_matches_generator():
    data = generate(42)
    for key in ("businesses", "past_quotes", "holdout"):
        assert json.loads((SEED / f"{key}.json").read_text()) == data[key], (
            f"seed/{key}.json is stale: run `python manage.py generate_seed`"
        )


def test_seed_totals_are_consistent_with_price_books():
    data = generate(42)
    prices = {
        (b["slug"], i["code"]): Decimal(i["unit_price"])
        for b in data["businesses"]
        for i in b["price_book"]
    }
    for q in data["past_quotes"] + data["holdout"]:
        total = sum(
            Decimal(li["quantity"]) * prices[(q["business"], li["code"])] for li in q["lines"]
        )
        assert total == Decimal(q["total"]), q["external_id"]


def test_holdout_is_not_in_library():
    data = generate(42)
    library_ids = {q["external_id"] for q in data["past_quotes"]}
    assert len(data["holdout"]) == 30
    assert not library_ids & {q["external_id"] for q in data["holdout"]}


def test_load_seed_is_idempotent(seeded):
    from quotes.management.commands.load_seed import load_seed

    load_seed(SEED)
    assert Business.objects.count() == 3
    assert PastQuote.objects.count() == 120
    assert PriceItem.objects.filter(business__trade="plumbing", code="TRIP_FEE").exists()
