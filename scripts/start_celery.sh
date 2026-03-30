#!/bin/bash
# 启动 Celery Worker 和 Beat 服务

cd "$(dirname "$0")/.."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate arcticquant

echo "启动 Celery Worker..."
celery -A backend.tasks worker -l INFO -Q data,models,trading --detach --pidfile=/tmp/celery_worker.pid --logfile=logs/celery_worker.log

echo "启动 Celery Beat..."
celery -A backend.tasks beat -l INFO --detach --pidfile=/tmp/celery_beat.pid --logfile=logs/celery_beat.log

echo "Celery 服务已启动"
echo "查看日志: tail -f logs/celery_*.log"
echo "停止服务: pkill -f 'celery.*worker' && pkill -f 'celery.*beat'"
