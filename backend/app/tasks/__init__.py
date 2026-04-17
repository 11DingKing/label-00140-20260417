# -*- coding: utf-8 -*-
"""Celery 任务包"""
from app.tasks.detection_tasks import run_video_detection_task, run_batch_detection_task
from app.tasks.model_tasks import auto_check_model_updates  # noqa: F401 注册定时任务

__all__ = ['run_video_detection_task', 'run_batch_detection_task', 'auto_check_model_updates']
