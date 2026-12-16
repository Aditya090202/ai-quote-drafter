from django.urls import path

from . import views

urlpatterns = [
    path("healthz", views.healthz, name="healthz"),
    # TODO(you): path("api/quotes/draft", ...), path("api/quotes/<int:pk>", ...),
    # path("api/quotes/<int:pk>/accept", ...), path("", ...)  # HTMX page
]
