# -*- coding: utf-8 -*-
"""全局异常处理器"""
import logging
import traceback
from flask import jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


class BusinessError(Exception):
    """业务异常"""
    def __init__(self, message, code=400):
        self.message = message
        self.code = code
        super().__init__(message)


def register_error_handlers(app):
    """注册全局异常处理器"""

    @app.errorhandler(BusinessError)
    def handle_business_error(e):
        logger.warning(f'业务异常: {e.message}')
        return jsonify({'code': e.code, 'message': e.message, 'data': None}), 200

    @app.errorhandler(400)
    def handle_bad_request(e):
        return jsonify({'code': 400, 'message': '请求参数错误', 'data': None}), 200

    @app.errorhandler(401)
    def handle_unauthorized(e):
        return jsonify({'code': 401, 'message': '未登录或登录已过期，请重新登录', 'data': None}), 401

    @app.errorhandler(403)
    def handle_forbidden(e):
        return jsonify({'code': 403, 'message': '权限不足', 'data': None}), 200

    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({'code': 404, 'message': '请求的资源不存在', 'data': None}), 200

    @app.errorhandler(405)
    def handle_method_not_allowed(e):
        return jsonify({'code': 405, 'message': '请求方法不允许', 'data': None}), 200

    @app.errorhandler(413)
    def handle_payload_too_large(e):
        return jsonify({'code': 413, 'message': '上传文件过大，最大支持100MB', 'data': None}), 200

    @app.errorhandler(422)
    def handle_unprocessable(e):
        return jsonify({'code': 422, 'message': '请求数据无法处理', 'data': None}), 200

    @app.errorhandler(429)
    def handle_too_many_requests(e):
        return jsonify({'code': 429, 'message': '请求过于频繁，请稍后再试', 'data': None}), 200

    @app.errorhandler(500)
    def handle_internal_error(e):
        logger.error(f'服务器内部错误: {traceback.format_exc()}')
        msg = '服务器内部错误'
        if app.config.get('DEBUG') or app.config.get('FLASK_ENV') == 'development':
            msg = f'{msg}: {str(e)}'
        return jsonify({'code': 500, 'message': msg, 'data': None}), 200

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(e):
        logger.error(f'数据库异常: {traceback.format_exc()}')
        from app.extensions import db
        db.session.rollback()
        return jsonify({'code': 500, 'message': '数据库操作异常', 'data': None}), 200

    @app.errorhandler(Exception)
    def handle_generic_error(e):
        if isinstance(e, HTTPException):
            return jsonify({'code': e.code, 'message': e.description, 'data': None}), e.code
        logger.error(f'未知异常: {traceback.format_exc()}')
        msg = '服务器内部错误'
        if app.config.get('DEBUG') or app.config.get('FLASK_ENV') == 'development':
            msg = f'{msg}: {str(e)}'
        return jsonify({'code': 500, 'message': msg, 'data': None}), 200
