# -*- coding: utf-8 -*-
"""检测结果模型"""
from datetime import datetime
from app.extensions import db


class DetectionResult(db.Model):
    """检测结果表"""
    __tablename__ = 'detection_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True, comment='用户ID')
    task_id = db.Column(db.Integer, db.ForeignKey('detection_tasks.id'), nullable=True, index=True, comment='关联任务ID')
    original_image = db.Column(db.String(512), nullable=False, comment='原始图像路径')
    result_image = db.Column(db.String(512), nullable=True, comment='结果图像路径')
    detection_json = db.Column(db.JSON, nullable=True, comment='检测结果JSON')
    object_count = db.Column(db.Integer, default=0, comment='检测到的目标数量')
    model_version = db.Column(db.String(64), nullable=True, comment='使用的模型版本')
    confidence_threshold = db.Column(db.Float, default=0.25, comment='置信度阈值')
    inference_time = db.Column(db.Float, nullable=True, comment='推理耗时(ms)')
    image_width = db.Column(db.Integer, nullable=True, comment='图像宽度')
    image_height = db.Column(db.Integer, nullable=True, comment='图像高度')
    detection_type = db.Column(db.String(20), default='single', comment='检测类型: single/batch/video')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='检测时间')

    __table_args__ = (
        db.Index('idx_user_created', 'user_id', 'created_at'),
        db.Index('idx_type_created', 'detection_type', 'created_at'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'taskId': self.task_id,
            'originalImage': self.original_image,
            'resultImage': self.result_image,
            'detectionJson': self.detection_json,
            'objectCount': self.object_count,
            'modelVersion': self.model_version,
            'confidenceThreshold': self.confidence_threshold,
            'inferenceTime': self.inference_time,
            'imageWidth': self.image_width,
            'imageHeight': self.image_height,
            'detectionType': self.detection_type,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
        }
