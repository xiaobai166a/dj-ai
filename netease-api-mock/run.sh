#!/bin/bash

# 网易云音乐 API 模拟服务启动脚本

set -e

echo "🎵 启动网易云音乐 API 模拟服务..."

# 检查 Python
python --version

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# 安装依赖
echo "安装依赖..."
pip install -q -r requirements.txt

# 启动服务
echo "✅ 启动服务在 http://localhost:3000"
python app.py
