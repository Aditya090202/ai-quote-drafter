from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Embed PastQuote.job_text into pgvector. YOU build this on Day 1 (D1-2)."

    def add_arguments(self, parser):
        parser.add_argument("--all", action="store_true", help="Re-embed rows that have one.")

    def handle(self, *args, **options):
        # TODO(D1-2) select PastQuotes with embedding NULL (or all with --all), call
        #   embed_many on their job_text in one go, set .embedding, bulk_update.
        #   Print how many rows and which backend. Must be safe to run twice.
        raise CommandError("not built yet: see TODO(D1-2)")
