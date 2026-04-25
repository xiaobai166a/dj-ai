#!/bin/bash
# 快速启动脚本 - 一键启动 Claudio 系统

set -e

echo "🎵 Claudio AI DJ 系统 - 快速启动"
echo ""

# 检查 Python 版本
echo "✓ 检查 Python 版本..."
python --version

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# 检查 .env
if [ ! -f ".env" ]; then
    echo "⚠️  未找到 .env 文件，创建中..."
    cp .env.example .env
    echo "❌ 请编辑 .env 文件并填入必要的 API 密钥"
    exit 1
fi

# 安装依赖
echo "安装依赖..."
pip install -q -r requirements.txt

# 数据库迁移
echo "数据库迁移..."
python manage.py migrate --noinput

# 收集静态文件
echo "收集静态文件..."
python manage.py collectstatic --noinput -q

echo ""
echo "✅ 系统已准备就绪！"
echo ""
echo "🚀 启动服务："
echo ""
echo "选项 1: WebSocket 支持 (推荐) - 支持实时通信"
echo "  daphne -b 0.0.0.0 -p 8000 config.asgi:application"
echo ""
echo "选项 2: 传统 WSGI 模式 - 更简单但无 WebSocket"
echo "  python manage.py runserver"
echo ""
echo "选项 3: Docker 方式 - 完整环境"
echo "  docker-compose up"
echo ""
echo "📖 访问地址："
echo "  管理后台: http://localhost:8000/admin"
echo "  API: http://localhost:8000/api"
echo "  WebSocket: ws://localhost:8000/ws/chat/{user_id}/"
