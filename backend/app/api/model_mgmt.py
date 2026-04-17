# -*- coding: utf-8 -*-
"""模型管理接口"""
import logging
from flask import Blueprint, request

from app.services.model_service import ModelService
from app.utils.response import success, error
from app.utils.decorators import admin_required, active_required, log_operation

logger = logging.getLogger(__name__)
model_bp = Blueprint('model', __name__)


@model_bp.route('', methods=['GET'])
@active_required
def list_models():
    """获取所有模型"""
    result = ModelService.list_models()
    return success(result)


@model_bp.route('/active', methods=['GET'])
@active_required
def get_active():
    """获取当前激活模型"""
    result = ModelService.get_active_model()
    return success(result)


@model_bp.route('/<int:model_id>', methods=['GET'])
@active_required
def get_model(model_id):
    """获取模型详情"""
    result = ModelService.get_model(model_id)
    return success(result)


@model_bp.route('/<int:model_id>/activate', methods=['PUT'])
@admin_required
@log_operation('ACTIVATE_MODEL', 'model')
def activate_model(model_id):
    """激活模型"""
    result = ModelService.set_active_model(model_id)
    return success(result, '模型已激活')


@model_bp.route('/download', methods=['POST'])
@admin_required
@log_operation('DOWNLOAD_MODEL', 'model')
def download_model():
    """下载模型"""
    data = request.get_json(silent=True)
    if not data:
        return error('请求数据不能为空')
    model_name = data.get('modelName')
    if not model_name:
        return error('请指定模型名称')
    result = ModelService.download_model(model_name)
    return success(result, '模型下载完成')


@model_bp.route('/<int:model_id>', methods=['DELETE'])
@admin_required
@log_operation('DELETE_MODEL', 'model')
def delete_model(model_id):
    """删除模型"""
    ModelService.delete_model(model_id)
    return success(None, '模型已删除')


@model_bp.route('/performance', methods=['GET'])
@active_required
def get_performance():
    """获取模型性能监控"""
    result = ModelService.get_model_performance()
    return success(result)


@model_bp.route('/check-updates', methods=['GET'])
@admin_required
def check_updates():
    """检查模型是否有远程更新（自动更新机制：先检查再决定是否下载）"""
    result = ModelService.check_updates()
    return success(result)
