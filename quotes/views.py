from django.db import connection
from django.http import JsonResponse


def healthz(request):
    with connection.cursor() as cur:
        cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        row = cur.fetchone()
    return JsonResponse({"status": "ok", "pgvector": row[0] if row else None})


# TODO(you): DRF views for POST /api/quotes/draft, PATCH /api/quotes/<id>,
# POST /api/quotes/<id>/accept, plus the HTMX page.
