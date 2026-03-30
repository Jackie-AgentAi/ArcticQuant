#!/bin/bash
# ArcticQuant 前端服务启动脚本

cd "$(dirname "$0")/frontend"

echo "启动 ArcticQuant 前端服务..."
npm run dev
