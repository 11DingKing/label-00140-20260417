# -*- coding: utf-8 -*-
"""检测任务模型"""
from datetime import datetime
from app.extensions import db


class DetectionTask(db.Model):
    """检测任务表"""
    __tablename__ = 'detection_tasks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True, comment='创建用户ID')
    task_type = db.Column(db.String(20), nullable=False, comment='任务类型: single/batch/video')
    status = db.Column(db.String(20), nullable=False, default='pending',
                       comment='任务状态: pending/processing/completed/failed')
    priority = db.Column(db.SmallInteger, default=5, comment='优先级 1-10 (10最高)')
    celery_task_id = db.Column(db.String(128), nullable=True, comment='Celery任务ID')
    total_files = db.Column(db.Integer, default=1, comment='总文件数')
    processed_files = db.Column(db.Integer, default=0, comment='已处理文件数')
    model_version = db.Column(db.String(64), nullable=True, comment='使用的模型版本')
    confidence_threshold = db.Column(db.Float, default=0.25, comment='置信度阈值')
    error_message = db.Column(db.Text, nullable=True, comment='错误信息')
    result_zip_path = db.Column(db.String(512), nullable=True, comment='批量结果ZIP路径')
    started_at = db.Column(db.DateTime, nullable=True, comment='开始处理时间')
    completed_at = db.Column(db.DateTime, nullable=True, comment='完成时间')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow,
                           onupdate=datetime.utcnow, comment='更新时间')

    detection_results = db.relationship('DetectionResult', backref='task', lazy='dynamic')

    __table_args__ = (
        db.Index('idx_user_status', 'user_id', 'status'),
        db.Index('idx_status_priority', 'status', 'priority'),
    )

    @property
    def progress(self):
        """计算处理进度百分比"""
        if self.total_files == 0:
            return 0
        return round(self.processed_files / self.total_files * 100, 1)

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'taskType': self.task_type,
            'status': self.status,
            'priority': self.priority,
            'celeryTaskId': self.celery_task_id,
            'totalFiles': self.total_files,
            'processedFiles': self.processed_files,
            'progress': self.progress,
            'modelVersion': self.model_version,
            'confidenceThreshold': self.confidence_threshold,
            'errorMessage': self.error_message,
            'resultZipPath': self.result_zip_path,
            'startedAt': self.started_at.isoformat() if self.started_at else None,
            'completedAt': self.completed_at.isoformat() if self.completed_at else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
        }
