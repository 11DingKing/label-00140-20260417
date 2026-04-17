# -*- coding: utf-8 -*-
"""模型管理服务"""
import os
import logging
import requests
from datetime import datetime
from flask import current_app
from app.extensions import db
from app.models.model_version import ModelVersion
from app.errors.handlers import BusinessError

logger = logging.getLogger(__name__)

YOLOV13_MODELS = {
    'yolov13n': {
        'description': 'YOLOv13 Nano - 超轻量级，适合边缘设备',
        'accuracy': 41.6,
        'url': 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt',
    },
    'yolov13s': {
        'description': 'YOLOv13 Small - 速度与精度平衡的默认选择',
        'accuracy': 48.0,
        'url': 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13s.pt',
    },
    'yolov13l': {
        'description': 'YOLOv13 Large - 高精度，适合服务器部署',
        'accuracy': 53.4,
        'url': 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13l.pt',
    },
    'yolov13x': {
        'description': 'YOLOv13 X-Large - 最高精度，需GPU支持',
        'accuracy': 54.8,
        'url': 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13x.pt',
    },
}


def _model_file_ready(model_path, min_size=10000):
    """检查模型文件是否真实存在且有效（非空、非损坏占位）"""
    if not model_path:
        return False
    try:
        return os.path.exists(model_path) and os.path.getsize(model_path) >= min_size
    except OSError:
        return False


class ModelService:
    """模型管理业务逻辑"""

    @staticmethod
    def list_models():
        """获取所有模型版本，并同步「文件是否存在」到 status"""
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        models = ModelVersion.query.order_by(ModelVersion.created_at.desc()).all()
        out = []
        for m in models:
            path = m.file_path if os.path.isabs(m.file_path) else os.path.join(model_dir, os.path.basename(m.file_path))
            file_ready = _model_file_ready(path)
            if m.status == 'ready' and not file_ready:
                m.status = 'pending'
                m.file_size = None
                db.session.commit()
            elif m.status != 'ready' and file_ready:
                m.status = 'ready'
                if not m.file_size:
                    try:
                        m.file_size = os.path.getsize(path)
                    except OSError:
                        pass
                db.session.commit()
            out.append(m.to_dict())
        return out

    @staticmethod
    def get_model(model_id):
        """获取单个模型详情"""
        model = ModelVersion.query.get(model_id)
        if not model:
            raise BusinessError('模型不存在', 404)
        return model.to_dict()

    @staticmethod
    def get_active_model():
        """获取当前激活的模型"""
        model = ModelVersion.query.filter_by(is_active=True).first()
        if not model:
            return None
        return model.to_dict()

    @staticmethod
    def set_active_model(model_id):
        """设置激活模型"""
        model = ModelVersion.query.get(model_id)
        if not model:
            raise BusinessError('模型不存在', 404)
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        path = model.file_path if os.path.isabs(model.file_path) else os.path.join(model_dir, os.path.basename(model.file_path))
        if not _model_file_ready(path):
            raise BusinessError('模型文件未下载或已损坏，请先下载该模型')

        ModelVersion.query.update({'is_active': False})
        model.is_active = True
        db.session.commit()

        from app.services.detection_service import _model_cache
        _model_cache.clear()

        logger.info(f'已激活模型: {model.name} v{model.version}')
        return model.to_dict()

    @staticmethod
    def download_model(model_name):
        """下载模型"""
        if model_name not in YOLOV13_MODELS:
            raise BusinessError(f'不支持的模型: {model_name}')

        info = YOLOV13_MODELS[model_name]
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, f'{model_name}.pt')

        existing = ModelVersion.query.filter_by(name=model_name, version='1.0').first()
        if existing and existing.status == 'ready' and _model_file_ready(model_path):
            return existing.to_dict()

        if not existing:
            mv = ModelVersion(
                name=model_name,
                version='1.0',
                file_path=model_path,
                description=info['description'],
                accuracy=info['accuracy'],
                download_url=info['url'],
                status='downloading',
            )
            db.session.add(mv)
            db.session.commit()
        else:
            mv = existing
            mv.status = 'downloading'
            db.session.commit()

        try:
            logger.info(f'开始下载模型 {model_name}...')
            resp = requests.get(info['url'], stream=True, timeout=600)
            resp.raise_for_status()
            total_size = 0
            with open(model_path, 'wb') as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
                    total_size += len(chunk)

            mv.file_size = total_size
            mv.status = 'ready'
            db.session.commit()
            logger.info(f'模型 {model_name} 下载完成，大小: {total_size} bytes')
            return mv.to_dict()
        except Exception as e:
            mv.status = 'error'
            db.session.commit()
            logger.error(f'模型 {model_name} 下载失败: {str(e)}')
            raise BusinessError(f'模型下载失败: {str(e)}')

    @staticmethod
    def delete_model(model_id):
        """删除模型"""
        model = ModelVersion.query.get(model_id)
        if not model:
            raise BusinessError('模型不存在', 404)
        if model.is_active:
            raise BusinessError('无法删除当前激活的模型')

        if model.file_path and os.path.exists(model.file_path):
            os.remove(model.file_path)

        db.session.delete(model)
        db.session.commit()
        logger.info(f'模型 {model.name} 已删除')
        return True

    @staticmethod
    def get_model_performance():
        """获取模型性能监控数据；返回已下载模型名列表供前端判断"""
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        all_models = ModelVersion.query.all()
        ready_names = set()
        for m in all_models:
            path = m.file_path if os.path.isabs(m.file_path) else os.path.join(model_dir, os.path.basename(m.file_path))
            if _model_file_ready(path):
                ready_names.add(m.name)
        models = [m for m in all_models if m.status == 'ready' or m.name in ready_names]
        import torch
        gpu_available = torch.cuda.is_available()
        gpu_name = torch.cuda.get_device_name(0) if gpu_available else None

        return {
            'models': [m.to_dict() for m in models],
            'gpuAvailable': gpu_available,
            'gpuName': gpu_name,
            'availableModels': list(YOLOV13_MODELS.keys()),
            'downloadedNames': list(ready_names),
        }

    @staticmethod
    def init_default_model():
        """初始化默认模型（启动时调用）；仅创建记录，状态为 pending，不标记为已下载"""
        if ModelVersion.query.first():
            return

        default_name = 'yolov13s'
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        for name, info in YOLOV13_MODELS.items():
            file_path = os.path.join(model_dir, f'{name}.pt')
            mv = ModelVersion(
                name=name,
                version='1.0',
                file_path=file_path,
                description=info['description'],
                accuracy=info['accuracy'],
                download_url=info['url'],
                is_active=(name == default_name),
                status='pending',
            )
            db.session.add(mv)
        db.session.commit()
        logger.info(f'默认模型记录已初始化，当前激活: {default_name}，需在模型管理中下载后使用')

    @staticmethod
    def check_updates():
        """检查模型是否有远程更新（对比本地文件大小与远程 Content-Length）"""
        model_dir = current_app.config.get('MODEL_FOLDER', '/app/models')
        out = []
        for name, info in YOLOV13_MODELS.items():
            local_path = os.path.join(model_dir, f'{name}.pt')
            local_size = os.path.getsize(local_path) if _model_file_ready(local_path) else None
            try:
                resp = requests.head(info['url'], timeout=10, allow_redirects=True)
                remote_size = int(resp.headers.get('Content-Length', 0)) or None
            except Exception as e:
                logger.warning(f'检查 {name} 更新失败: {e}')
                out.append({'name': name, 'hasUpdate': False, 'localSize': local_size, 'remoteSize': None, 'error': str(e)})
                continue
            has_update = remote_size and (local_size is None or remote_size != local_size)
            out.append({
                'name': name,
                'hasUpdate': bool(has_update),
                'localSize': local_size,
                'remoteSize': remote_size,
            })
        return out
