from django.urls import path

from . import views

urlpatterns = [
    path("healthz", views.healthz, name="healthz"),
    # TODO(D2-1..D2-3) API routes (quotes/api.py):
    #   path("api/quotes/draft", ...), path("api/quotes/<int:pk>", ...),
    #   path("api/quotes/<int:pk>/accept", ...)
    # TODO(D3-1) the HTMX page: path("", ...) rendering quotes/index.html, plus its partials
]
