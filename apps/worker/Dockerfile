FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
  && rm -rf /var/lib/apt/lists/*

COPY apps/worker/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY packages /app/packages
ENV PYTHONPATH=/app:/app/packages/core:/app/packages/detection:/app/packages/dfir

COPY apps/worker /app/apps/worker
WORKDIR /app/apps/worker

CMD ["celery", "-A", "worker.celery_app:celery_app", "worker", "--loglevel=INFO"]
