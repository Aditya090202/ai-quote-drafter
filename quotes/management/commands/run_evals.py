from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Score drafts against seed/holdout.json. YOU build this on Day 2 (D2-4, D2-5)."

    def add_arguments(self, parser):
        parser.add_argument("--k", type=int, action="append", help="Retrieval k; repeatable.")
        parser.add_argument("--limit", type=int, default=None, help="Only the first N cases.")

    def handle(self, *args, **options):
        # TODO(D2-4) for each held-out case (seed/holdout.json; never in the library):
        #   run the draft pipeline WITHOUT saving (generate_draft), then score it:
        #   - line-item F1 on price_item_code sets
        #   - total within 15% of the true total (yes/no)
        #   - valid output (no exception, retries not exhausted)
        #   - cost (USD) and latency (ms)
        # TODO(D2-5) run it for k=5 and k=0 (default: --k 5 --k 0) and write
        #   evals/results/<timestamp>.json plus a markdown table (mean F1, % within 15%,
        #   valid rate, mean cost, p50/p95 latency) to paste into the README.
        #   Optional third row: a no-LLM baseline that copies the nearest past quote's lines.
        raise CommandError("not built yet: see TODO(D2-4)")
