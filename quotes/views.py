from django.db import connection
from django.http import JsonResponse


def healthz(request):
    with connection.cursor() as cur:
        cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        row = cur.fetchone()
    return JsonResponse({"status": "ok", "pgvector": row[0] if row else None})


# TODO(D3-1) the HTMX page views (index, draft partial, edit, accept). They call quotes/services.py.
