# -*- coding: utf-8 -*-
"""认证接口"""
import logging
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.auth_service import AuthService
from app.utils.response import success, error
from app.utils.validators import validate_username, validate_password, validate_email
from app.utils.decorators import log_operation, active_required
from app.extensions import limiter

logger = logging.getLogger(__name__)
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
@log_operation('LOGIN', 'auth')
def login():
    """用户登录"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    username = data.get('username', '').strip()
    password = data.get('password', '')

    ok, msg = validate_username(username)
    if not ok:
        return error(msg)

    result = AuthService.login(username, password, request.remote_addr)
    return success(result, '登录成功')


@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5 per minute")
@log_operation('REGISTER', 'auth')
def register():
    """用户注册"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    username = data.get('username', '').strip()
    password = data.get('password', '')
    email = data.get('email', '').strip() or None
    nickname = data.get('nickname', '').strip() or None

    ok, msg = validate_username(username)
    if not ok:
        return error(msg)
    ok, msg = validate_password(password)
    if not ok:
        return error(msg)
    if email:
        ok, msg = validate_email(email)
        if not ok:
            return error(msg)

    result = AuthService.register(username, password, email, nickname)
    return success(result, '注册成功')


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新Token"""
    user_id = get_jwt_identity()
    result = AuthService.refresh_token(user_id)
    return success(result, 'Token刷新成功')


@auth_bp.route('/profile', methods=['GET'])
@active_required
def get_profile():
    """获取个人信息"""
    user_id = get_jwt_identity()
    result = AuthService.get_profile(user_id)
    return success(result)


@auth_bp.route('/profile', methods=['PUT'])
@active_required
@log_operation('UPDATE_PROFILE', 'auth')
def update_profile():
    """更新个人信息"""
    user_id = get_jwt_identity()
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    nickname = data.get('nickname')
    email = data.get('email')
    avatar = data.get('avatar')

    if email:
        ok, msg = validate_email(email)
        if not ok:
            return error(msg)

    result = AuthService.update_profile(user_id, nickname, email, avatar)
    return success(result, '更新成功')


@auth_bp.route('/change-password', methods=['PUT'])
@active_required
@log_operation('CHANGE_PASSWORD', 'auth')
def change_password():
    """修改密码"""
    user_id = get_jwt_identity()
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    old_password = data.get('oldPassword', '')
    new_password = data.get('newPassword', '')

    ok, msg = validate_password(new_password)
    if not ok:
        return error(msg)

    AuthService.change_password(user_id, old_password, new_password)
    return success(None, '密码修改成功')
