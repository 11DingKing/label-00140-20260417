# -*- coding: utf-8 -*-
"""检测相关 Celery 任务：批量与视频异步执行"""
import logging
from app import create_app
from app.extensions import celery_app
from app.services.detection_service import DetectionService

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name='detection.run_video')
def run_video_detection_task(self, task_id, user_id, video_path, confidence, model_name=None):
    """异步执行视频检测，更新任务状态与结果"""
    app = create_app()
    with app.app_context():
        try:
            DetectionService.run_video_for_task(
                int(task_id), int(user_id), video_path,
                float(confidence) if confidence is not None else None,
                model_name
            )
        except Exception as e:
            logger.exception(f'视频检测任务 {task_id} 失败: {e}')
            raise


@celery_app.task(bind=True, name='detection.run_batch')
def run_batch_detection_task(self, task_id, user_id, paths_with_filenames, confidence, model_name=None):
    """异步执行批量图片检测，更新任务状态与结果。paths_with_filenames: [(abs_path, original_filename), ...]"""
    app = create_app()
    with app.app_context():
        try:
            DetectionService.run_batch_for_task(
                int(task_id), int(user_id), paths_with_filenames,
                float(confidence) if confidence is not None else None,
                model_name
            )
        except Exception as e:
            logger.exception(f'批量检测任务 {task_id} 失败: {e}')
            raise
