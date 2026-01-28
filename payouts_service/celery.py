from __future__ import annotations

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "payouts_service.settings")

app = Celery("payouts_service")

# Read configuration from Django settings, using the `CELERY_` namespace.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Discover tasks.py in Django apps.
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self) -> None:  # pragma: no cover - helper task
    print(f"Request: {self.request!r}")

