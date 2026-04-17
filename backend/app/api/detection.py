# -*- coding: utf-8 -*-
"""检测接口"""
import os
import uuid
import logging
from datetime import datetime
from flask import Blueprint, request, send_file, current_app, Response
from flask_jwt_extended import get_jwt_identity

from app.services.detection_service import DetectionService
from app.extensions import db
from app.models.task import DetectionTask
from app.utils.response import success, error, paginate
from app.utils.validators import allowed_image_file, allowed_video_file, validate_confidence
from app.utils.decorators import active_required, log_operation

logger = logging.getLogger(__name__)
detection_bp = Blueprint('detection', __name__)


@detection_bp.route('/single', methods=['POST'])
@active_required
@log_operation('DETECT_SINGLE', 'detection')
def detect_single():
    """单张图片检测"""
    user_id = get_jwt_identity()

    if 'image' not in request.files:
        return error('请上传图片文件')

    image_file = request.files['image']
    if not image_file.filename:
        return error('文件名不能为空')
    if not allowed_image_file(image_file.filename):
        return error('不支持的图片格式，支持: JPG/PNG/BMP/WebP/TIFF')

    confidence = request.form.get('confidence')
    model_name = request.form.get('modelName')

    conf = None
    if confidence:
        ok, val = validate_confidence(confidence)
        if not ok:
            return error(val)
        conf = val

    result = DetectionService.detect_single(user_id, image_file, conf, model_name)
    return success(result, '检测完成')


@detection_bp.route('/batch', methods=['POST'])
@active_required
@log_operation('DETECT_BATCH', 'detection')
def detect_batch():
    """批量图片检测 — 所有请求均通过 Celery 异步队列执行，立即返回 taskId"""
    user_id = get_jwt_identity()

    if 'images' not in request.files:
        return error('请上传图片文件')

    image_files = request.files.getlist('images')
    if len(image_files) == 0:
        return error('请至少上传一张图片')
    if len(image_files) > current_app.config.get('MAX_BATCH_SIZE', 10):
        return error(f'批量上传最多{current_app.config.get("MAX_BATCH_SIZE", 10)}张')

    for f in image_files:
        if not allowed_image_file(f.filename):
            return error(f'文件 {f.filename} 格式不支持')

    confidence = request.form.get('confidence')
    model_name = request.form.get('modelName')
    try:
        priority = max(1, min(10, int(request.form.get('priority', 5))))
    except (TypeError, ValueError):
        priority = 5

    conf = None
    if confidence:
        ok, val = validate_confidence(confidence)
        if not ok:
            return error(val)
        conf = val

    # 先保存上传文件，再将路径列表交给 Celery Worker 处理
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
    os.makedirs(upload_dir, exist_ok=True)
    paths_with_filenames = []
    for f in image_files:
        parts = f.filename.rsplit('.', 1)
        ext = parts[1].lower() if len(parts) > 1 and parts[1] else 'jpg'
        path = os.path.join(upload_dir, f'{uuid.uuid4().hex[:12]}.{ext}')
        f.save(path)
        paths_with_filenames.append((path, f.filename))

    task = DetectionTask(
        user_id=user_id,
        task_type='batch',
        status='pending',
        total_files=len(paths_with_filenames),
        processed_files=0,
        confidence_threshold=conf or 0.25,
        model_version=model_name,
        priority=priority,
    )
    db.session.add(task)
    db.session.commit()

    from app.tasks.detection_tasks import run_batch_detection_task
    async_result = run_batch_detection_task.apply_async(
        args=[task.id, user_id, paths_with_filenames, conf, model_name],
        priority=priority,
    )
    task.celery_task_id = async_result.id
    db.session.commit()

    return success({'taskId': task.id}, '批量检测任务已提交，请稍候...')


@detection_bp.route('/video', methods=['POST'])
@active_required
@log_operation('DETECT_VIDEO', 'detection')
def detect_video():
    """视频文件检测 — 所有请求均通过 Celery 异步队列执行，立即返回 taskId"""
    user_id = get_jwt_identity()

    if 'video' not in request.files:
        return error('请上传视频文件')

    video_file = request.files['video']
    if not video_file.filename:
        return error('请选择视频文件')
    if not allowed_video_file(video_file.filename):
        return error('不支持的视频格式，支持: MP4/AVI/MOV/MKV')

    try:
        confidence = float(request.form.get('confidence', 0.25))
    except (TypeError, ValueError):
        confidence = 0.25
    model_name = request.form.get('modelName')
    try:
        priority = max(1, min(10, int(request.form.get('priority', 5))))
    except (TypeError, ValueError):
        priority = 5

    # 先保存视频文件，再将路径交给 Celery Worker 处理
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
    os.makedirs(upload_dir, exist_ok=True)
    parts = video_file.filename.rsplit('.', 1)
    ext = parts[1].lower() if len(parts) > 1 and parts[1] else 'mp4'
    video_path = os.path.join(upload_dir, f'{uuid.uuid4().hex[:12]}.{ext}')
    video_file.save(video_path)

    task = DetectionTask(
        user_id=user_id,
        task_type='video',
        status='pending',
        total_files=0,
        processed_files=0,
        confidence_threshold=confidence,
        model_version=model_name,
        priority=priority,
    )
    db.session.add(task)
    db.session.commit()

    from app.tasks.detection_tasks import run_video_detection_task
    async_result = run_video_detection_task.apply_async(
        args=[task.id, user_id, video_path, confidence, model_name],
        priority=priority,
    )
    task.celery_task_id = async_result.id
    db.session.commit()

    return success({'taskId': task.id}, '视频检测任务已提交，请稍候...')


@detection_bp.route('/results', methods=['GET'])
@active_required
def list_results():
    """获取检测结果列表"""
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 20, type=int)
    detection_type = request.args.get('type')
    result = DetectionService.list_results(user_id, page, per_page, detection_type)
    return success(result)


@detection_bp.route('/results/<int:result_id>', methods=['GET'])
@active_required
def get_result(result_id):
    """获取检测结果详情"""
    user_id = get_jwt_identity()
    result = DetectionService.get_result(result_id, user_id)
    return success(result)


@detection_bp.route('/results/<int:result_id>', methods=['DELETE'])
@active_required
@log_operation('DELETE_RESULT', 'detection')
def delete_result(result_id):
    """删除检测结果"""
    user_id = get_jwt_identity()
    DetectionService.delete_result(result_id, user_id)
    return success(None, '删除成功')


@detection_bp.route('/statistics', methods=['GET'])
@active_required
def get_statistics():
    """获取检测统计"""
    user_id = get_jwt_identity()
    result = DetectionService.get_statistics(user_id)
    return success(result)


@detection_bp.route('/download/<path:filepath>', methods=['GET'])
@active_required
def download_file(filepath):
    """下载结果文件"""
    base_dir = current_app.config['RESULT_FOLDER']
    full_path = os.path.join(base_dir, filepath)
    if not os.path.exists(full_path):
        return error('文件不存在', 404)
    return send_file(full_path, as_attachment=True)
