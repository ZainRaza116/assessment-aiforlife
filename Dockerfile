FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN adduser --disabled-password --gecos "" appuser
WORKDIR /app

# Install system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl \
    && rm -rf /var/lib/apt/lists/*

# Copy metadata first (cache layer)
COPY pyproject.toml README.md ./

# Copy Alembic config and migrations
COPY alembic.ini ./alembic.ini
COPY migrations ./migrations

# Copy scripts directory
COPY scripts ./scripts

# Copy source before installing in editable mode
COPY src ./src

# Install Python dependencies
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir -e .   

USER appuser
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD curl -f http://localhost:8080/v1/healthz || exit 1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]