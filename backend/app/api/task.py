# -*- coding: utf-8 -*-
"""任务管理接口"""
import logging
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity

from app.services.task_service import TaskService
from app.utils.response import success, error
from app.utils.validators import validate_priority
from app.utils.decorators import active_required, log_operation

logger = logging.getLogger(__name__)
task_bp = Blueprint('task', __name__)


@task_bp.route('', methods=['GET'])
@active_required
def list_tasks():
    """获取任务列表"""
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 20, type=int)
    status = request.args.get('status')
    task_type = request.args.get('type')
    result = TaskService.list_tasks(user_id, page, per_page, status, task_type)
    return success(result)


@task_bp.route('/<int:task_id>', methods=['GET'])
@active_required
def get_task(task_id):
    """获取任务详情"""
    user_id = get_jwt_identity()
    result = TaskService.get_task(task_id, user_id)
    return success(result)


@task_bp.route('/<int:task_id>/status', methods=['GET'])
@active_required
def get_status(task_id):
    """查询任务状态"""
    user_id = get_jwt_identity()
    result = TaskService.get_task_status(task_id, user_id)
    return success(result)


@task_bp.route('/<int:task_id>/priority', methods=['PUT'])
@active_required
@log_operation('UPDATE_PRIORITY', 'task')
def update_priority(task_id):
    """更新任务优先级"""
    user_id = get_jwt_identity()
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')

    priority = data.get('priority')
    ok, val = validate_priority(priority)
    if not ok:
        return error(val)

    result = TaskService.update_priority(task_id, user_id, val)
    return success(result, '优先级更新成功')


@task_bp.route('/<int:task_id>/cancel', methods=['PUT'])
@active_required
@log_operation('CANCEL_TASK', 'task')
def cancel_task(task_id):
    """取消任务"""
    user_id = get_jwt_identity()
    result = TaskService.cancel_task(task_id, user_id)
    return success(result, '任务已取消')


@task_bp.route('/<int:task_id>', methods=['DELETE'])
@active_required
@log_operation('DELETE_TASK', 'task')
def delete_task(task_id):
    """删除任务"""
    user_id = get_jwt_identity()
    TaskService.delete_task(task_id, user_id)
    return success(None, '任务已删除')


@task_bp.route('/statistics', methods=['GET'])
@active_required
def get_statistics():
    """获取任务统计"""
    user_id = get_jwt_identity()
    result = TaskService.get_task_statistics(user_id)
    return success(result)
