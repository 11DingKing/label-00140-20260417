# -*- coding: utf-8 -*-
"""数据模型"""
from app.models.user import User, OperationLog
from app.models.detection import DetectionResult
from app.models.task import DetectionTask
from app.models.model_version import ModelVersion

__all__ = ['User', 'OperationLog', 'DetectionResult', 'DetectionTask', 'ModelVersion']
