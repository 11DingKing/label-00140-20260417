# -*- coding: utf-8 -*-
"""用户管理接口（管理员）"""
import logging
from flask import Blueprint, request

from app.services.user_service import UserService
from app.utils.response import success, error
from app.utils.validators import validate_username, validate_password, validate_email
from app.utils.decorators import admin_required, log_operation

logger = logging.getLogger(__name__)
user_bp = Blueprint('user', __name__)


@user_bp.route('', methods=['GET'])
@admin_required
def list_users():
    """获取用户列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 20, type=int)
    keyword = request.args.get('keyword')
    role = request.args.get('role')
    status = request.args.get('status', type=int)
    result = UserService.list_users(page, per_page, keyword, role, status)
    return success(result)


@user_bp.route('/<int:user_id>', methods=['GET'])
@admin_required
def get_user(user_id):
    """获取用户详情"""
    result = UserService.get_user(user_id)
    return success(result)


@user_bp.route('', methods=['POST'])
@admin_required
@log_operation('CREATE_USER', 'user')
def create_user():
    """创建用户"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    username = data.get('username', '').strip()
    password = data.get('password', '')
    email = data.get('email', '').strip() or None
    nickname = data.get('nickname', '').strip() or None
    role = data.get('role', 'user')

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
    if role not in ('admin', 'user'):
        return error('角色值无效，仅支持 admin 或 user')

    result = UserService.create_user(username, password, email, nickname, role)
    return success(result, '创建成功')


@user_bp.route('/<int:user_id>', methods=['PUT'])
@admin_required
@log_operation('UPDATE_USER', 'user')
def update_user(user_id):
    """更新用户"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    nickname = data.get('nickname')
    email = data.get('email')
    role = data.get('role')
    status = data.get('status')

    if email:
        ok, msg = validate_email(email)
        if not ok:
            return error(msg)
    if role and role not in ('admin', 'user'):
        return error('角色值无效')

    result = UserService.update_user(user_id, nickname, email, role, status)
    return success(result, '更新成功')


@user_bp.route('/<int:user_id>/reset-password', methods=['PUT'])
@admin_required
@log_operation('RESET_PASSWORD', 'user')
def reset_password(user_id):
    """重置密码"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    new_password = data.get('newPassword', '')
    ok, msg = validate_password(new_password)
    if not ok:
        return error(msg)

    UserService.reset_password(user_id, new_password)
    return success(None, '密码重置成功')


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@admin_required
@log_operation('DELETE_USER', 'user')
def delete_user(user_id):
    """删除用户"""
    UserService.delete_user(user_id)
    return success(None, '删除成功')


@user_bp.route('/logs', methods=['GET'])
@admin_required
def get_logs():
    """获取操作日志"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 20, type=int)
    user_id = request.args.get('userId', type=int)
    action = request.args.get('action')
    result = UserService.get_operation_logs(page, per_page, user_id, action)
    return success(result)


@user_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """管理后台统计数据"""
    result = UserService.get_dashboard_stats()
    return success(result)
