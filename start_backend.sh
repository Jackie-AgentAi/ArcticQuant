#!/bin/bash
# ArcticQuant 后端服务启动脚本

cd "$(dirname "$0")"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate arcticquant

echo "启动 ArcticQuant 后端服务..."
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
