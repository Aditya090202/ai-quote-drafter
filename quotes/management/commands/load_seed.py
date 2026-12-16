import json
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from quotes.models import Business, PastQuote, PastQuoteLine, PriceItem


def load_seed(seed_dir: Path) -> tuple[int, int]:
    businesses = json.loads((seed_dir / "businesses.json").read_text())
    past_quotes = json.loads((seed_dir / "past_quotes.json").read_text())
    with transaction.atomic():
        by_slug: dict[str, Business] = {}
        for b in businesses:
            business, _ = Business.objects.update_or_create(
                name=b["name"], defaults={"trade": b["trade"]}
            )
            by_slug[b["slug"]] = business
            for item in b["price_book"]:
                PriceItem.objects.update_or_create(
                    business=business,
                    code=item["code"],
                    defaults={
                        "name": item["name"],
                        "unit": item["unit"],
                        "unit_price": Decimal(item["unit_price"]),
                    },
                )
        for q in past_quotes:
            business = by_slug[q["business"]]
            pq, _ = PastQuote.objects.update_or_create(
                external_id=q["external_id"],
                defaults={
                    "business": business,
                    "trade": q["trade"],
                    "job_text": q["job_text"],
                    "total": Decimal(q["total"]),
                },
            )
            pq.lines.all().delete()
            items = {p.code: p for p in business.price_items.all()}
            PastQuoteLine.objects.bulk_create(
                PastQuoteLine(
                    past_quote=pq,
                    price_item=items[line["code"]],
                    quantity=Decimal(line["quantity"]),
                )
                for line in q["lines"]
            )
    return len(businesses), len(past_quotes)


class Command(BaseCommand):
    help = "Load seed/businesses.json and seed/past_quotes.json (idempotent). Skips holdout."

    def handle(self, *args, **options):
        n_b, n_q = load_seed(Path(settings.BASE_DIR) / "seed")
        self.stdout.write(f"Loaded {n_b} businesses and {n_q} past quotes.")
