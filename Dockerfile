# syntax=docker/dockerfile:1
FROM python:3.11-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

FROM base AS builder
RUN pip install --no-cache-dir poetry poetry-plugin-export
COPY pyproject.toml ./
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes || true

FROM base AS runtime
COPY --from=builder /app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt || true
COPY src ./src
ENV PYTHONPATH=/app/src
# usuario no-root
RUN useradd -m appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn", "llmops_observability.app:app", "--host", "0.0.0.0", "--port", "8000"]
