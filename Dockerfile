FROM python:3.11-slim

WORKDIR /app

# Dependencias primero (mejor cache de capas)
COPY requirements-all.txt ./
RUN pip install --no-cache-dir -r requirements-all.txt

COPY src ./src
ENV PYTHONPATH=/app/src

EXPOSE 8000

CMD ["uvicorn", "llmops_observability.app:app", "--host", "0.0.0.0", "--port", "8000"]
