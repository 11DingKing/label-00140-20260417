# -*- coding: utf-8 -*-
"""模型管理相关 Celery 任务：定时自动检查并更新模型"""
import logging
from app import create_app
from app.extensions import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name='model.auto_check_updates')
def auto_check_model_updates():
    """定时任务：每隔 6 小时自动检查所有模型是否有远程更新，发现新版本则自动下载覆盖"""
    app = create_app()
    with app.app_context():
        from app.services.model_service import ModelService
        logger.info('[定时] 开始自动检查模型更新...')
        try:
            updates = ModelService.check_updates()
        except Exception as e:
            logger.error(f'[定时] 获取模型更新信息失败: {e}')
            return

        updated, skipped, failed = [], [], []
        for item in updates:
            name = item.get('name', '')
            if item.get('error'):
                logger.warning(f'[定时] 模型 {name} 检查更新出错: {item["error"]}')
                skipped.append(name)
                continue
            if item.get('hasUpdate'):
                logger.info(
                    f'[定时] 模型 {name} 发现新版本 '
                    f'(本地 {item.get("localSize")} B → 远程 {item.get("remoteSize")} B)，开始自动下载...'
                )
                try:
                    ModelService.download_model(name)
                    logger.info(f'[定时] 模型 {name} 自动更新成功')
                    updated.append(name)
                except Exception as e:
                    logger.error(f'[定时] 模型 {name} 自动更新失败: {e}')
                    failed.append(name)
            else:
                logger.info(f'[定时] 模型 {name} 已是最新，无需更新')

        logger.info(
            f'[定时] 模型更新检查完成：已更新={updated}，跳过={skipped}，失败={failed}'
        )
