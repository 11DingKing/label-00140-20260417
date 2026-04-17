# -*- coding: utf-8 -*-
"""权限装饰器"""
from functools import wraps
from flask import request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.utils.response import error
from app.models.user import User, OperationLog
from app.extensions import db


def admin_required(fn):
    """管理员权限装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))
        if not user or not user.is_admin:
            return error('权限不足，仅管理员可执行此操作', 403)
        if user.status == 0:
            return error('账号已被禁用', 403)
        return fn(*args, **kwargs)
    return wrapper


def active_required(fn):
    """活跃用户权限装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))
        if not user:
            return error('用户不存在', 404)
        if user.status == 0:
            return error('账号已被禁用', 403)
        return fn(*args, **kwargs)
    return wrapper


def log_operation(action, target=None):
    """操作日志装饰器"""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            try:
                user_id = None
                try:
                    verify_jwt_in_request(optional=True)
                    user_id = get_jwt_identity()
                except Exception:
                    pass

                log = OperationLog(
                    user_id=int(user_id) if user_id is not None else None,
                    action=action,
                    target=target or fn.__name__,
                    detail=f'{request.method} {request.path}',
                    ip_address=request.remote_addr,
                )
                db.session.add(log)
                db.session.commit()
            except Exception:
                db.session.rollback()
            return result
        return wrapper
    return decorator
