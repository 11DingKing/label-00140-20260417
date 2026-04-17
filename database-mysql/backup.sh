#!/bin/bash
# -*- coding: utf-8 -*-
# YOLOv13 检测系统 - MySQL 数据库自动备份脚本
# 使用方法: 添加到 crontab 实现定期备份
# crontab -e
# 0 2 * * * /path/to/backup.sh >> /var/log/db_backup.log 2>&1

set -euo pipefail

DB_HOST="${DB_HOST:-mysql}"
DB_PORT="${DB_PORT:-3306}"
DB_USER="${DB_USER:-root}"
DB_PASS="${DB_PASS:-yolov13_db_pass}"
DB_NAME="${DB_NAME:-yolov13_detect}"

BACKUP_DIR="${BACKUP_DIR:-/backups/mysql}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.sql.gz"

mkdir -p "${BACKUP_DIR}"

echo "[$(date)] 开始备份数据库 ${DB_NAME}..."

mysqldump \
    -h "${DB_HOST}" \
    -P "${DB_PORT}" \
    -u "${DB_USER}" \
    -p"${DB_PASS}" \
    --single-transaction \
    --routines \
    --triggers \
    --events \
    --add-drop-table \
    --set-gtid-purged=OFF \
    "${DB_NAME}" | gzip > "${BACKUP_FILE}"

FILE_SIZE=$(du -sh "${BACKUP_FILE}" | cut -f1)
echo "[$(date)] 备份完成: ${BACKUP_FILE} (${FILE_SIZE})"

echo "[$(date)] 清理 ${RETENTION_DAYS} 天前的旧备份..."
find "${BACKUP_DIR}" -name "${DB_NAME}_*.sql.gz" -mtime "+${RETENTION_DAYS}" -delete
REMAINING=$(find "${BACKUP_DIR}" -name "${DB_NAME}_*.sql.gz" | wc -l)
echo "[$(date)] 当前保留备份数: ${REMAINING}"

echo "[$(date)] 数据库备份任务完成"
