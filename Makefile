PY=python
PIP=pip
UVICORN=uvicorn

.PHONY: setup dev test lint format migrate seed docker-build docker-up clean

setup:
	$(PIP) install -U pip
	$(PIP) install -e .

dev:
	$(UVICORN) src.main:app --reload --port 8000

test:
	$(PY) -m pytest

format:
	$(PY) -m black src tests
	$(PY) -m isort src tests

lint:
	$(PY) -m ruff check src tests

migrate:
	alembic upgrade head

seed:
	$(PY) scripts/seed_data.py

docker-build:
	docker build -t respiratory-backend:latest .

docker-up:
	docker compose up --build

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
