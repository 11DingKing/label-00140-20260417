# -*- coding: utf-8 -*-
"""Celery Worker / Beat 入口"""
from kombu import Queue
from app import create_app
from app.extensions import celery_app
from app.tasks import run_video_detection_task, run_batch_detection_task  # noqa: F401 注册检测任务
from app.tasks.model_tasks import auto_check_model_updates  # noqa: F401 注册定时任务

flask_app = create_app()
flask_app.app_context().push()

# 优先级队列配置（Redis broker 通过 task_queue_max_priority 支持 0-9 的优先级，数值越大优先级越高）
celery_app.conf.task_queue_max_priority = 10
celery_app.conf.task_default_priority = 5
celery_app.conf.task_queues = (
    Queue('celery', max_priority=10),
)

# 定时任务计划：每 6 小时自动检查所有模型是否有更新，发现新版本则自动下载覆盖
celery_app.conf.beat_schedule = {
    'auto-check-and-download-model-updates-every-6h': {
        'task': 'model.auto_check_updates',
        'schedule': 21600.0,  # 6 小时（秒）
    },
}
celery_app.conf.timezone = 'UTC'
