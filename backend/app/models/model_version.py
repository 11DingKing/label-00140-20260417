# -*- coding: utf-8 -*-
"""模型版本管理"""
from datetime import datetime
from app.extensions import db


class ModelVersion(db.Model):
    """模型版本表"""
    __tablename__ = 'model_versions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(64), nullable=False, comment='模型名称 如 yolov13s')
    version = db.Column(db.String(32), nullable=False, comment='版本号')
    file_path = db.Column(db.String(512), nullable=False, comment='模型文件路径')
    file_size = db.Column(db.BigInteger, nullable=True, comment='文件大小(bytes)')
    description = db.Column(db.Text, nullable=True, comment='模型描述')
    accuracy = db.Column(db.Float, nullable=True, comment='mAP精度')
    is_active = db.Column(db.Boolean, default=False, comment='是否为当前使用的模型')
    download_url = db.Column(db.String(512), nullable=True, comment='下载链接')
    detection_count = db.Column(db.Integer, default=0, comment='累计检测次数')
    avg_inference_time = db.Column(db.Float, nullable=True, comment='平均推理耗时(ms)')
    status = db.Column(db.String(20), default='ready', comment='状态: downloading/ready/error')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow,
                           onupdate=datetime.utcnow, comment='更新时间')

    __table_args__ = (
        db.UniqueConstraint('name', 'version', name='uq_name_version'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'version': self.version,
            'filePath': self.file_path,
            'fileSize': self.file_size,
            'description': self.description,
            'accuracy': self.accuracy,
            'isActive': self.is_active,
            'downloadUrl': self.download_url,
            'detectionCount': self.detection_count,
            'avgInferenceTime': self.avg_inference_time,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
        }
