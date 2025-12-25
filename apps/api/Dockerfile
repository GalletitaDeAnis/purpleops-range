FROM python:3.11-slim

WORKDIR /app

# System deps (build + health)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl \
  && rm -rf /var/lib/apt/lists/*

COPY apps/api/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy shared packages (lightweight, kept in-repo)
COPY packages /app/packages
ENV PYTHONPATH=/app:/app/packages/core:/app/packages/detection:/app/packages/dfir

COPY apps/api /app/apps/api
COPY scripts /app/scripts
COPY docs /app/docs
COPY scenarios /app/scenarios
WORKDIR /app/apps/api

EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
