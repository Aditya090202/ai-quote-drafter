.PHONY: up down reset migrate seed embed setup run evals psql shell test lint fmt

# Settings (OPENAI_API_KEY, QUOTE_MODEL, EMBEDDING_BACKEND, ...) live in .env (git-ignored).
-include .env
export

up:          ## start Postgres 17 + pgvector on :5432
	docker compose up -d --wait db

down:        ## stop the stack (data is kept)
	docker compose down

reset:       ## stop and DELETE all data, then start fresh
	docker compose down -v && $(MAKE) up setup

migrate:     ## create tables (and the vector extension)
	uv run python manage.py migrate

seed:        ## load 3 businesses, price books and 120 past quotes (idempotent)
	uv run python manage.py load_seed

embed:       ## embed past quotes into pgvector (D1-2)
	uv run python manage.py embed_past_quotes

setup: migrate seed  ## first run after `make up`

run:         ## Django on http://localhost:8000 (admin at /admin, page at /)
	uv run python manage.py runserver

evals:       ## score drafts on the 30 held-out quotes, k=5 vs k=0 (D2-4, D2-5)
	uv run python manage.py run_evals --k 5 --k 0

psql:        ## SQL shell on the quotes database
	docker compose exec db psql -U postgres quotes

shell:       ## Django shell, for trying the agent by hand
	uv run python manage.py shell

test:        ## offline: never calls OpenAI
	EMBEDDING_BACKEND=hashing uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run python manage.py makemigrations --check --dry-run

fmt:
	uv run ruff check --fix .
	uv run ruff format .
