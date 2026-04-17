# -*- coding: utf-8 -*-
"""应用配置"""
import os
from datetime import timedelta


class BaseConfig:
    """基础配置"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'yolov13-detect-system-secret-key-2025')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
    }

    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-yolov13-secret-key-2025')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', '/app/uploads')
    RESULT_FOLDER = os.getenv('RESULT_FOLDER', '/app/results')
    MODEL_FOLDER = os.getenv('MODEL_FOLDER', '/app/models')

    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://redis:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://redis:6379/1')

    YOLO_MODEL_NAME = os.getenv('YOLO_MODEL_NAME', 'yolov13s')
    YOLO_CONFIDENCE = float(os.getenv('YOLO_CONFIDENCE', '0.25'))
    YOLO_IOU_THRESHOLD = float(os.getenv('YOLO_IOU_THRESHOLD', '0.45'))

    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp', 'webp', 'tiff'}
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wmv'}
    MAX_BATCH_SIZE = 10


class DevelopmentConfig(BaseConfig):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:yolov13_db_pass@mysql:3306/yolov13_detect?charset=utf8mb4'
    )
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(BaseConfig):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:yolov13_db_pass@mysql:3306/yolov13_detect?charset=utf8mb4'
    )
    LOG_LEVEL = 'WARNING'


class TestingConfig(BaseConfig):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    LOG_LEVEL = 'DEBUG'


config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}
