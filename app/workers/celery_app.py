from celery import Celery
from ..config import settings

celery_app = Celery(
    "cms_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

# Periodic tasks (Beat)
celery_app.conf.beat_schedule = {
    "publish-scheduled-posts-every-minute": {
        "task": "app.workers.tasks.publish_scheduled_posts",
        "schedule": 60.0,  # Every minute
    },
}
