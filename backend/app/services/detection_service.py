# -*- coding: utf-8 -*-
"""检测服务"""
import os
import io
import time
import uuid
import zipfile
import logging
import numpy as np
from datetime import datetime
from PIL import Image
import cv2

from flask import current_app
from app.extensions import db
from app.models.detection import DetectionResult
from app.models.task import DetectionTask
from app.models.model_version import ModelVersion
from app.errors.handlers import BusinessError

logger = logging.getLogger(__name__)

_model_cache = {}

# 尝试使用的模型顺序（当前模型不可用时按此顺序回退）
_MODEL_FALLBACK_ORDER = ('yolov13s', 'yolov13n', 'yolov13l', 'yolov13x')


def _get_model(model_name=None):
    """获取或缓存 YOLO 模型；若指定/当前模型不可用则自动尝试其他已存在文件的模型"""
    from ultralytics import YOLO

    if model_name is None:
        active = ModelVersion.query.filter_by(is_active=True).first()
        model_name = active.name if active else 'yolov13s'

    model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
    to_try = [model_name] + [n for n in _MODEL_FALLBACK_ORDER if n != model_name]

    for name in to_try:
        if name in _model_cache:
            return _model_cache[name], name

        model_path = os.path.join(model_dir, f'{name}.pt')
        if not os.path.exists(model_path) or os.path.getsize(model_path) < 10000:
            continue

        try:
            model = YOLO(model_path)
            _model_cache[name] = model
            if name != model_name:
                logger.warning(f'当前模型 {model_name} 不可用，已自动切换为 {name}')
            else:
                logger.info(f'模型 {name} 加载成功')
            return model, name
        except (RuntimeError, OSError) as e:
            if 'zip archive' in str(e) or 'central directory' in str(e) or 'failed loading' in str(e):
                logger.warning(f'模型文件 {model_path} 已损坏，已删除: {e}')
                try:
                    os.remove(model_path)
                except OSError:
                    pass
                if name in _model_cache:
                    del _model_cache[name]
            continue

    raise BusinessError(
        f'模型 {model_name} 文件已损坏或未下载完成，且无其他可用模型。请到「模型管理」中下载至少一个模型（如 yolov13s）后再试',
        400
    )


def _run_detection(model, image_path, confidence=0.25, iou=0.45):
    """执行单张图片检测"""
    start_time = time.time()
    results = model.predict(
        source=image_path,
        conf=confidence,
        iou=iou,
        verbose=False,
    )
    inference_time = (time.time() - start_time) * 1000

    result = results[0]
    boxes = result.boxes
    detections = []
    for i in range(len(boxes)):
        box = boxes.xyxy[i].cpu().numpy().tolist()
        conf = float(boxes.conf[i].cpu().numpy())
        cls_id = int(boxes.cls[i].cpu().numpy())
        cls_name = result.names.get(cls_id, str(cls_id)) if isinstance(getattr(result, 'names', None), dict) else (result.names[cls_id] if cls_id < len(result.names) else str(cls_id))
        detections.append({
            'bbox': [round(v, 2) for v in box],
            'confidence': round(conf, 4),
            'classId': cls_id,
            'className': cls_name,
        })

    return {
        'detections': detections,
        'objectCount': len(detections),
        'inferenceTime': round(inference_time, 2),
        'imageWidth': result.orig_shape[1],
        'imageHeight': result.orig_shape[0],
    }, result


def _save_result_image(result, output_path):
    """保存带标注的结果图片"""
    annotated = result.plot()
    if annotated is None:
        raise BusinessError('无法生成标注图', 500)
    arr = np.asarray(annotated)
    if arr.ndim == 3 and arr.shape[2] == 3:
        img = Image.fromarray(arr[..., ::-1])  # BGR -> RGB
    else:
        img = Image.fromarray(arr)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, quality=95)
    return output_path


class DetectionService:
    """检测业务逻辑"""

    @staticmethod
    def detect_single(user_id, image_file, confidence=None, model_name=None):
        """单张图片检测"""
        conf = confidence or current_app.config.get('YOLO_CONFIDENCE', 0.25)
        iou = current_app.config.get('YOLO_IOU_THRESHOLD', 0.45)

        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        result_dir = os.path.join(current_app.config['RESULT_FOLDER'], str(user_id))
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(result_dir, exist_ok=True)

        parts = image_file.filename.rsplit('.', 1)
        file_ext = parts[1].lower() if len(parts) > 1 and parts[1] else 'jpg'
        file_id = uuid.uuid4().hex[:12]
        original_filename = f'{file_id}.{file_ext}'
        result_filename = f'{file_id}_result.{file_ext}'

        original_path = os.path.join(upload_dir, original_filename)
        result_path = os.path.join(result_dir, result_filename)
        image_file.save(original_path)

        try:
            model, used_model = _get_model(model_name)
            detection_data, raw_result = _run_detection(model, original_path, conf, iou)
            _save_result_image(raw_result, result_path)
        except BusinessError:
            raise
        except Exception as e:
            logger.exception('单图检测失败')
            raise BusinessError(f'检测失败: {str(e)}', 500)

        task = DetectionTask(
            user_id=user_id,
            task_type='single',
            status='completed',
            total_files=1,
            processed_files=1,
            model_version=used_model,
            confidence_threshold=conf,
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )
        db.session.add(task)
        db.session.flush()

        record = DetectionResult(
            user_id=user_id,
            task_id=task.id,
            original_image=f'/uploads/{user_id}/{original_filename}',
            result_image=f'/results/{user_id}/{result_filename}',
            detection_json=detection_data['detections'],
            object_count=detection_data['objectCount'],
            model_version=used_model,
            confidence_threshold=conf,
            inference_time=detection_data['inferenceTime'],
            image_width=detection_data['imageWidth'],
            image_height=detection_data['imageHeight'],
            detection_type='single',
        )
        db.session.add(record)
        db.session.flush()
        result_id = int(record.id)
        task_id = int(task.id)
        original_image = record.original_image
        result_image = record.result_image

        mv = ModelVersion.query.filter_by(name=used_model, is_active=True).first()
        if mv:
            mv.detection_count += 1
            if mv.avg_inference_time:
                mv.avg_inference_time = (mv.avg_inference_time + detection_data['inferenceTime']) / 2
            else:
                mv.avg_inference_time = detection_data['inferenceTime']

        db.session.commit()
        logger.info(f'用户{user_id} 单图检测完成, 检测到{detection_data["objectCount"]}个目标, '
                     f'耗时{detection_data["inferenceTime"]}ms')

        return {
            **detection_data,
            'resultId': result_id,
            'taskId': task_id,
            'originalImage': original_image,
            'resultImage': result_image,
            'modelVersion': used_model,
        }

    @staticmethod
    def detect_batch_sync(user_id, image_files, confidence=None, model_name=None):
        """批量图片同步检测"""
        conf = confidence or current_app.config.get('YOLO_CONFIDENCE', 0.25)
        iou = current_app.config.get('YOLO_IOU_THRESHOLD', 0.45)

        task = DetectionTask(
            user_id=user_id,
            task_type='batch',
            status='processing',
            total_files=len(image_files),
            processed_files=0,
            model_version=model_name,
            confidence_threshold=conf,
            started_at=datetime.utcnow(),
        )
        db.session.add(task)
        db.session.commit()

        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        result_dir = os.path.join(current_app.config['RESULT_FOLDER'], str(user_id))
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(result_dir, exist_ok=True)

        model, used_model = _get_model(model_name)
        results_list = []

        for image_file in image_files:
            try:
                parts = image_file.filename.rsplit('.', 1)
                file_ext = parts[1].lower() if len(parts) > 1 and parts[1] else 'jpg'
                file_id = uuid.uuid4().hex[:12]
                original_filename = f'{file_id}.{file_ext}'
                result_filename = f'{file_id}_result.{file_ext}'

                original_path = os.path.join(upload_dir, original_filename)
                result_path = os.path.join(result_dir, result_filename)
                image_file.save(original_path)

                detection_data, raw_result = _run_detection(model, original_path, conf, iou)
                _save_result_image(raw_result, result_path)

                record = DetectionResult(
                    user_id=user_id,
                    task_id=task.id,
                    original_image=f'/uploads/{user_id}/{original_filename}',
                    result_image=f'/results/{user_id}/{result_filename}',
                    detection_json=detection_data['detections'],
                    object_count=detection_data['objectCount'],
                    model_version=used_model,
                    confidence_threshold=conf,
                    inference_time=detection_data['inferenceTime'],
                    image_width=detection_data['imageWidth'],
                    image_height=detection_data['imageHeight'],
                    detection_type='batch',
                )
                db.session.add(record)
                task.processed_files += 1
                db.session.commit()

                results_list.append({
                    **detection_data,
                    'resultId': record.id,
                    'originalImage': record.original_image,
                    'resultImage': record.result_image,
                    'filename': image_file.filename,
                })
            except Exception as e:
                logger.error(f'批量检测文件 {image_file.filename} 失败: {str(e)}')
                task.processed_files += 1
                results_list.append({
                    'filename': image_file.filename,
                    'error': str(e),
                })

        zip_filename = f'batch_{task.id}_{uuid.uuid4().hex[:8]}.zip'
        zip_path = os.path.join(result_dir, zip_filename)
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for r in results_list:
                if 'resultImage' in r:
                    img_path = os.path.join(
                        current_app.config['RESULT_FOLDER'],
                        str(user_id),
                        os.path.basename(r['resultImage'])
                    )
                    if os.path.exists(img_path):
                        zf.write(img_path, os.path.basename(img_path))

        task.status = 'completed'
        task.model_version = used_model
        task.result_zip_path = f'/results/{user_id}/{zip_filename}'
        task.completed_at = datetime.utcnow()
        db.session.commit()

        logger.info(f'用户{user_id} 批量检测完成, 共{len(image_files)}张')
        return {
            'taskId': task.id,
            'totalFiles': len(image_files),
            'results': results_list,
            'zipPath': task.result_zip_path,
        }

    @staticmethod
    def detect_video(user_id, video_file, confidence=None, model_name=None):
        """视频文件检测：逐帧分析并写入任务与结果（业务逻辑在 Service 层，符合分层架构）"""
        conf = confidence or current_app.config.get('YOLO_CONFIDENCE', 0.25)
        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        result_dir = os.path.join(current_app.config['RESULT_FOLDER'], str(user_id))
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(result_dir, exist_ok=True)

        parts = video_file.filename.rsplit('.', 1)
        ext = parts[1].lower() if len(parts) > 1 and parts[1] else 'mp4'
        file_id = uuid.uuid4().hex[:12]
        video_path = os.path.join(upload_dir, f'{file_id}.{ext}')
        video_file.save(video_path)

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise BusinessError('无法打开视频文件', 400)

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        task = DetectionTask(
            user_id=user_id,
            task_type='video',
            status='processing',
            total_files=total_frames,
            processed_files=0,
            confidence_threshold=conf,
            started_at=datetime.utcnow(),
        )
        db.session.add(task)
        db.session.commit()

        model, used_model = _get_model(model_name)
        task.model_version = used_model
        db.session.commit()

        # 按不超过 25fps 的采样率逐帧分析，确保达到 >25fps 分析覆盖率
        frame_interval = max(1, int(fps / 25))
        all_detections = []
        frame_idx = 0
        total_objects = 0

        def _cls_name(r, cls_id):
            if isinstance(getattr(r, 'names', None), dict):
                return r.names.get(cls_id, str(cls_id))
            return r.names[cls_id] if cls_id < len(r.names) else str(cls_id)

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_idx % frame_interval == 0:
                    start_t = time.time()
                    results = model.predict(source=frame, conf=conf, verbose=False)
                    inf_time = (time.time() - start_t) * 1000
                    r = results[0]
                    frame_dets = []
                    for i in range(len(r.boxes)):
                        box = r.boxes.xyxy[i].cpu().numpy().tolist()
                        conf_val = float(r.boxes.conf[i].cpu().numpy())
                        cid = int(r.boxes.cls[i].cpu().numpy())
                        frame_dets.append({
                            'bbox': [round(v, 2) for v in box],
                            'confidence': round(conf_val, 4),
                            'classId': cid,
                            'className': _cls_name(r, cid),
                        })
                    total_objects += len(frame_dets)
                    all_detections.append({
                        'frameIndex': frame_idx,
                        'timestamp': round(frame_idx / fps, 2),
                        'detections': frame_dets,
                        'objectCount': len(frame_dets),
                        'inferenceTime': round(inf_time, 2),
                    })
                    task.processed_files = frame_idx + 1
                    db.session.commit()
                frame_idx += 1
        finally:
            cap.release()

        task.status = 'completed'
        task.completed_at = datetime.utcnow()

        record = DetectionResult(
            user_id=user_id,
            task_id=task.id,
            original_image=f'/uploads/{user_id}/{file_id}.{ext}',
            result_image=None,
            detection_json={'frames': all_detections, 'totalFrames': total_frames, 'fps': fps},
            object_count=total_objects,
            model_version=used_model,
            confidence_threshold=conf,
            image_width=width,
            image_height=height,
            detection_type='video',
        )
        db.session.add(record)
        db.session.commit()

        logger.info(f'用户{user_id} 视频检测完成, 处理{len(all_detections)}帧, 检测到{total_objects}个目标')
        return {
            'taskId': task.id,
            'resultId': record.id,
            'totalFrames': total_frames,
            'analyzedFrames': len(all_detections),
            'fps': fps,
            'totalObjects': total_objects,
            'modelVersion': used_model,
            'frameResults': all_detections[:50],
        }

    @staticmethod
    def run_video_for_task(task_id, user_id, video_path, confidence=None, model_name=None):
        """异步任务：对已保存的视频文件执行检测并更新指定任务（供 Celery 调用）"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        if task.status not in ('pending', 'processing'):
            return
        task.status = 'processing'
        task.started_at = datetime.utcnow()
        db.session.commit()

        conf = confidence or current_app.config.get('YOLO_CONFIDENCE', 0.25)
        base_name = os.path.basename(video_path)
        file_id, ext = (base_name.rsplit('.', 1)[0], base_name.rsplit('.', 1)[1]) if '.' in base_name else (base_name, 'mp4')

        try:
            model, used_model = _get_model(model_name)
            task.model_version = used_model
            db.session.commit()
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            db.session.commit()
            raise

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            task.status = 'failed'
            task.error_message = '无法打开视频文件'
            task.completed_at = datetime.utcnow()
            db.session.commit()
            return

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # 按不超过 25fps 的采样率逐帧分析，确保达到 >25fps 分析覆盖率
        frame_interval = max(1, int(fps / 25))
        all_detections = []
        frame_idx = 0
        total_objects = 0

        def _cls_name(r, cls_id):
            if isinstance(getattr(r, 'names', None), dict):
                return r.names.get(cls_id, str(cls_id))
            return r.names[cls_id] if cls_id < len(r.names) else str(cls_id)

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_idx % frame_interval == 0:
                    start_t = time.time()
                    results = model.predict(source=frame, conf=conf, verbose=False)
                    inf_time = (time.time() - start_t) * 1000
                    r = results[0]
                    frame_dets = []
                    for i in range(len(r.boxes)):
                        box = r.boxes.xyxy[i].cpu().numpy().tolist()
                        conf_val = float(r.boxes.conf[i].cpu().numpy())
                        cid = int(r.boxes.cls[i].cpu().numpy())
                        frame_dets.append({
                            'bbox': [round(v, 2) for v in box],
                            'confidence': round(conf_val, 4),
                            'classId': cid,
                            'className': _cls_name(r, cid),
                        })
                    total_objects += len(frame_dets)
                    all_detections.append({
                        'frameIndex': frame_idx,
                        'timestamp': round(frame_idx / fps, 2),
                        'detections': frame_dets,
                        'objectCount': len(frame_dets),
                        'inferenceTime': round(inf_time, 2),
                    })
                    task.processed_files = frame_idx + 1
                    db.session.commit()
                frame_idx += 1
        finally:
            cap.release()

        task.status = 'completed'
        task.completed_at = datetime.utcnow()

        record = DetectionResult(
            user_id=user_id,
            task_id=task.id,
            original_image=f'/uploads/{user_id}/{base_name}',
            result_image=None,
            detection_json={'frames': all_detections, 'totalFrames': total_frames, 'fps': fps},
            object_count=total_objects,
            model_version=used_model,
            confidence_threshold=conf,
            image_width=width,
            image_height=height,
            detection_type='video',
        )
        db.session.add(record)
        db.session.commit()
        logger.info(f'异步视频检测任务 {task_id} 完成')

    @staticmethod
    def run_batch_for_task(task_id, user_id, paths_with_filenames, confidence=None, model_name=None):
        """异步任务：对已保存的图片路径列表执行批量检测并更新指定任务（供 Celery 调用）"""
        task = DetectionTask.query.filter_by(id=task_id, user_id=user_id).first()
        if not task:
            raise BusinessError('任务不存在', 404)
        if task.status not in ('pending', 'processing'):
            return
        task.status = 'processing'
        task.started_at = datetime.utcnow()
        db.session.commit()

        conf = confidence or current_app.config.get('YOLO_CONFIDENCE', 0.25)
        iou = current_app.config.get('YOLO_IOU_THRESHOLD', 0.45)
        result_dir = os.path.join(current_app.config['RESULT_FOLDER'], str(user_id))
        os.makedirs(result_dir, exist_ok=True)

        try:
            model, used_model = _get_model(model_name)
            task.model_version = used_model
            db.session.commit()
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            db.session.commit()
            raise

        results_list = []
        for original_path, original_filename in paths_with_filenames:
            try:
                file_id = uuid.uuid4().hex[:12]
                ext = original_path.rsplit('.', 1)[1].lower() if '.' in original_path else 'jpg'
                result_filename = f'{file_id}_result.{ext}'
                result_path = os.path.join(result_dir, result_filename)

                detection_data, raw_result = _run_detection(model, original_path, conf, iou)
                _save_result_image(raw_result, result_path)

                rel_orig = f'/uploads/{user_id}/{os.path.basename(original_path)}'
                record = DetectionResult(
                    user_id=user_id,
                    task_id=task.id,
                    original_image=rel_orig,
                    result_image=f'/results/{user_id}/{result_filename}',
                    detection_json=detection_data['detections'],
                    object_count=detection_data['objectCount'],
                    model_version=used_model,
                    confidence_threshold=conf,
                    inference_time=detection_data['inferenceTime'],
                    image_width=detection_data['imageWidth'],
                    image_height=detection_data['imageHeight'],
                    detection_type='batch',
                )
                db.session.add(record)
                task.processed_files += 1
                db.session.commit()
                results_list.append({
                    'resultId': record.id,
                    'originalImage': record.original_image,
                    'resultImage': record.result_image,
                    'filename': original_filename,
                })
            except Exception as e:
                logger.error(f'批量异步检测 {original_path} 失败: {str(e)}')
                task.processed_files += 1
                results_list.append({'filename': original_filename, 'error': str(e)})

        zip_filename = f'batch_{task.id}_{uuid.uuid4().hex[:8]}.zip'
        zip_path = os.path.join(result_dir, zip_filename)
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for r in results_list:
                if 'resultImage' in r:
                    img_path = os.path.join(result_dir, os.path.basename(r['resultImage']))
                    if os.path.exists(img_path):
                        zf.write(img_path, os.path.basename(img_path))

        task.status = 'completed'
        task.result_zip_path = f'/results/{user_id}/{zip_filename}'
        task.completed_at = datetime.utcnow()
        db.session.commit()
        logger.info(f'异步批量检测任务 {task_id} 完成')

    @staticmethod
    def get_result(result_id, user_id):
        """获取单条检测结果"""
        record = DetectionResult.query.filter_by(id=result_id, user_id=user_id).first()
        if not record:
            raise BusinessError('检测结果不存在', 404)
        return record.to_dict()

    @staticmethod
    def list_results(user_id, page=1, per_page=20, detection_type=None):
        """获取检测结果列表"""
        query = DetectionResult.query.filter_by(user_id=user_id)
        if detection_type:
            query = query.filter_by(detection_type=detection_type)
        query = query.order_by(DetectionResult.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return {
            'list': [r.to_dict() for r in pagination.items],
            'total': pagination.total,
            'page': page,
            'perPage': per_page,
        }

    @staticmethod
    def delete_result(result_id, user_id):
        """删除检测结果"""
        record = DetectionResult.query.filter_by(id=result_id, user_id=user_id).first()
        if not record:
            raise BusinessError('检测结果不存在', 404)

        for path_attr in ['original_image', 'result_image']:
            rel_path = getattr(record, path_attr)
            if rel_path:
                abs_path = os.path.join(current_app.root_path, '..', rel_path.lstrip('/'))
                if os.path.exists(abs_path):
                    os.remove(abs_path)

        db.session.delete(record)
        db.session.commit()
        logger.info(f'用户{user_id} 删除检测结果 {result_id}')
        return True

    @staticmethod
    def get_statistics(user_id):
        """获取检测统计数据"""
        from sqlalchemy import func
        total = DetectionResult.query.filter_by(user_id=user_id).count()
        total_objects = db.session.query(
            func.sum(DetectionResult.object_count)
        ).filter_by(user_id=user_id).scalar() or 0
        avg_time = db.session.query(
            func.avg(DetectionResult.inference_time)
        ).filter_by(user_id=user_id).scalar() or 0

        type_stats = db.session.query(
            DetectionResult.detection_type,
            func.count(DetectionResult.id)
        ).filter_by(user_id=user_id).group_by(DetectionResult.detection_type).all()

        recent = DetectionResult.query.filter_by(user_id=user_id)\
            .order_by(DetectionResult.created_at.desc()).limit(7).all()

        return {
            'totalDetections': total,
            'totalObjects': int(total_objects),
            'avgInferenceTime': round(float(avg_time), 2),
            'typeStats': {t: c for t, c in type_stats},
            'recentDetections': [r.to_dict() for r in recent],
        }
