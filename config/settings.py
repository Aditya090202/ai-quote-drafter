"""Django settings for the AI quote drafter. All runtime config comes from the environment."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default)


def _env_float(name: str) -> float | None:
    value = _env(name)
    return float(value) if value else None


SECRET_KEY = _env("DJANGO_SECRET_KEY", "dev-only-change-me")
DEBUG = _env("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = _env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,0.0.0.0").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "rest_framework",
    "quotes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _env("POSTGRES_DB", "quotes"),
        "USER": _env("POSTGRES_USER", "postgres"),
        "PASSWORD": _env("POSTGRES_PASSWORD", "postgres"),
        "HOST": _env("POSTGRES_HOST", "localhost"),
        "PORT": _env("POSTGRES_PORT", "5432"),
    }
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Demo project: no auth on the API. In production this sits behind the business's session/token.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"quotes": {"handlers": ["console"], "level": "INFO"}},
}

# --- AI settings -------------------------------------------------------------
QUOTE_MODEL = _env("QUOTE_MODEL", "openai:gpt-5.4-mini")
QUOTE_MODEL_TIMEOUT_S = float(_env("QUOTE_MODEL_TIMEOUT_S", "45"))
QUOTE_MODEL_RETRIES = int(_env("QUOTE_MODEL_RETRIES", "2"))
EMBEDDING_BACKEND = _env("EMBEDDING_BACKEND", "openai")  # "openai" | "hashing"
EMBEDDING_MODEL = _env("EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_DIM = 1536
MODEL_PRICE_INPUT_PER_M = _env_float("MODEL_PRICE_INPUT_PER_M")
MODEL_PRICE_OUTPUT_PER_M = _env_float("MODEL_PRICE_OUTPUT_PER_M")
RETRIEVAL_K = int(_env("RETRIEVAL_K", "5"))
LOW_CONFIDENCE_THRESHOLD = float(_env("LOW_CONFIDENCE_THRESHOLD", "0.6"))
