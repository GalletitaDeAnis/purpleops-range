from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "purpleops_api",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# Task names live in worker
PROCESS_EVIDENCE_TASK = "worker.tasks.process_evidence"
