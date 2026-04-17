#!/bin/sh
set -e
# 内置 yolov13s：若挂载的 /app/models 里没有，则从镜像内预置目录拷贝，保证 up 后模型就绪
if [ ! -f /app/models/yolov13s.pt ] && [ -f /app/models_baked/yolov13s.pt ]; then
  cp -n /app/models_baked/yolov13s.pt /app/models/yolov13s.pt
  echo "[entrypoint] 已从镜像拷贝内置模型 yolov13s.pt 到 /app/models"
fi
exec "$@"
