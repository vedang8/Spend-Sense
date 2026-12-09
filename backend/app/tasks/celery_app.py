from celery import Celery
from app.core.config import settings
from app.common.constants import APP_NAME
from app.common.enums import QueueType, QueueTaskType

celery_app = Celery(
    APP_NAME,
    broker = settings.REDIS_URL,
    include = ["app.tasks.email_tasks"],
)

celery_app.conf.update(
    accept_content = ["json"],
    task_serializer = "json",
    result_serializer = "json",
    task_default_queue = QueueType.SEND_EMAIL.value,
    task_routes = {
        QueueTaskType.SEND_OTP_VERIFICATION_EMAIL.value: {
            "queue": QueueType.SEND_EMAIL.value,
        },
    },
    broker_connection_retry_on_startup = True,
    task_acks_late = True,
    worker_prefetch_multiplier = 1,
)
