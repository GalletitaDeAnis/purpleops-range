from celery import Celery
from worker.config import settings

celery_app = Celery(
    "purpleops_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.autodiscover_tasks(["worker"])
