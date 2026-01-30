import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "readexia.settings")

app = Celery("readexia")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "catalog-sync-every-6h": {
        "task": "ingestion.tasks.catalog_sync",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    "daily-aggregation": {
        "task": "ingestion.tasks.daily_aggregation",
        "schedule": crontab(minute=30, hour=2),  # 2:30 AM Tashkent
    },
}
