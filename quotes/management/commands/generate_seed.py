import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from quotes.seed_gen import generate


class Command(BaseCommand):
    help = "Regenerate seed/*.json (deterministic). The output is committed so evals are stable."

    def add_arguments(self, parser):
        parser.add_argument("--seed", type=int, default=42)

    def handle(self, *args, seed, **options):
        data = generate(seed)
        out = Path(settings.BASE_DIR) / "seed"
        out.mkdir(exist_ok=True)
        for key in ("businesses", "past_quotes", "holdout"):
            (out / f"{key}.json").write_text(json.dumps(data[key], indent=2) + "\n")
        self.stdout.write(
            f"Wrote {len(data['businesses'])} businesses, {len(data['past_quotes'])} past quotes,"
            f" {len(data['holdout'])} held-out quotes to {out}/"
        )
