# -*- coding: utf-8 -*-
"""Flask 应用工厂"""
import os
import logging
from flask import Flask
from flask_cors import CORS

from app.config import config_map
from app.extensions import db, migrate, jwt, limiter, celery_app


def create_app(config_name=None):
    """创建并配置 Flask 应用"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map['development']))

    _init_logging(app)
    _init_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)

    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    return app


def _init_logging(app):
    """初始化日志系统"""
    log_level = app.config.get('LOG_LEVEL', 'INFO')
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    app.logger.setLevel(getattr(logging, log_level))


def _init_jwt_handlers(app):
    """JWT 错误回调：统一返回 401 及标准格式，避免 422"""
    from flask import jsonify
    from app.extensions import jwt

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'code': 401, 'message': '登录已过期，请重新登录', 'data': None}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        return jsonify({'code': 401, 'message': '无效的登录凭证，请重新登录', 'data': None}), 401

    @jwt.unauthorized_loader
    def unauthorized_callback(error_string):
        return jsonify({'code': 401, 'message': '未登录或登录已过期，请重新登录', 'data': None}), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({'code': 401, 'message': '登录已失效，请重新登录', 'data': None}), 401


def _init_extensions(app):
    """初始化 Flask 扩展"""
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    _init_jwt_handlers(app)
    limiter.init_app(app)
    celery_app.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
    )

    with app.app_context():
        db.create_all()


def _register_blueprints(app):
    """注册蓝图"""
    from flask import send_from_directory
    from app.api.auth import auth_bp
    from app.api.detection import detection_bp
    from app.api.user import user_bp
    from app.api.model_mgmt import model_bp
    from app.api.task import task_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(detection_bp, url_prefix='/api/detection')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(model_bp, url_prefix='/api/models')
    app.register_blueprint(task_bp, url_prefix='/api/tasks')

    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.route('/results/<path:filename>')
    def serve_results(filename):
        return send_from_directory(app.config['RESULT_FOLDER'], filename)


def _register_error_handlers(app):
    """注册全局异常处理"""
    from app.errors.handlers import register_error_handlers
    register_error_handlers(app)
