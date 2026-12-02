from __future__ import annotations

import os
from typing import Any

from celery import Celery, Task

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")


class ThrottledTask(Task):  # type: ignore[misc]
    """Recuperação do beat não consulta o banco fora do expediente (apps.common.offhours)."""

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        from apps.common import offhours

        if offhours.skip_background(self.name):
            return None
        return super().__call__(*args, **kwargs)


app = Celery("saas_backend", task_cls=ThrottledTask)
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
