# -*- coding: utf-8 -*-
"""任务管理服务"""
import logging
from app.extensions import db
from app.models.task import DetectionTask
from app.errors.handlers import BusinessError

logger = logging.getLogger(__name__)


class TaskService:
    """任务管理业务逻辑"""

    @staticmethod
    def list_tasks(user_id, page=1, per_page=20, status=None, task_type=None):
        """获取任务列表"""
        query = DetectionTask.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        if task_type:
            query = query.filter_by(task_type=task_type)
        query = query.order_by(DetectionTask.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return {
            'list': [t.to_dict() for t in pagination.items],
            'total': pagination.total,
            'page': page,
            'perPage': per_page,
        }

    @staticmethod
    def get_task(task_id, user_id):
        """获取任务详情"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        results = [r.to_dict() for r in task.detection_results.all()]
        data = task.to_dict()
        data['results'] = results
        return data

    @staticmethod
    def get_task_status(task_id, user_id):
        """查询任务状态"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        return {
            'id': task.id,
            'status': task.status,
            'progress': task.progress,
            'processedFiles': task.processed_files,
            'totalFiles': task.total_files,
        }

    @staticmethod
    def update_priority(task_id, user_id, priority):
        """更新任务优先级"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        if task.status not in ('pending',):
            raise BusinessError('仅等待中的任务可修改优先级')
        task.priority = priority
        db.session.commit()
        logger.info(f'任务 {task_id} 优先级已更新为 {priority}')
        return task.to_dict()

    @staticmethod
    def cancel_task(task_id, user_id):
        """取消任务"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        if task.status in ('completed', 'failed'):
            raise BusinessError('任务已结束，无法取消')

        if task.celery_task_id:
            from app.extensions import celery_app
            celery_app.control.revoke(task.celery_task_id, terminate=True)

        task.status = 'failed'
        task.error_message = '用户手动取消'
        db.session.commit()
        logger.info(f'用户{user_id} 取消任务 {task_id}')
        return task.to_dict()

    @staticmethod
    def delete_task(task_id, user_id):
        """删除任务及关联的检测结果"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        if task.status == 'processing':
            raise BusinessError('处理中的任务无法删除，请先取消')

        for result in task.detection_results.all():
            db.session.delete(result)

        db.session.delete(task)
        db.session.commit()
        logger.info(f'用户{user_id} 删除任务 {task_id} 及关联结果')
        return True

    @staticmethod
    def get_task_statistics(user_id=None):
        """获取任务统计"""
        from sqlalchemy import func
        query = DetectionTask.query
        if user_id:
            query = query.filter_by(user_id=user_id)

        status_counts = query.with_entities(
            DetectionTask.status, func.count(DetectionTask.id)
        ).group_by(DetectionTask.status).all()

        total = query.count()
        return {
            'total': total,
            'statusCounts': {s: c for s, c in status_counts},
        }
