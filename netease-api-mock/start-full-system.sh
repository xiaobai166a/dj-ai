#!/bin/bash

# 完整的 Claudio 系统启动脚本
# 同时启动网易云音乐 API 模拟服务和 Claudio AI DJ 系统

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DJ_AI_DIR="$(dirname "$SCRIPT_DIR")/dj-ai"

echo "🎵 Claudio AI DJ 系统 - 完整启动"
echo ""
echo "📂 项目结构:"
echo "  - 网易 API 服务: $SCRIPT_DIR"
echo "  - DJ AI 系统:    $DJ_AI_DIR"
echo ""

# 启动网易 API 服务
echo "1️⃣  启动网易云音乐 API 模拟服务..."
cd "$SCRIPT_DIR"

if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

pip install -q -r requirements.txt

# 后台启动 Flask 服务
python app.py > netease-api.log 2>&1 &
NETEASE_PID=$!
echo "✅ 网易 API 服务已启动 (PID: $NETEASE_PID) - http://localhost:3000"

# 等待服务启动
sleep 2

# 检查服务是否运行
if ! curl -s http://localhost:3000/health > /dev/null; then
    echo "❌ 网易 API 服务启动失败"
    kill $NETEASE_PID 2>/dev/null || true
    exit 1
fi

echo "✅ 网易 API 服务健康检查通过"
echo ""

# 启动 Claudio DJ 系统
echo "2️⃣  启动 Claudio AI DJ 系统..."
cd "$DJ_AI_DIR"

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  已创建 .env 文件，请编辑并填入必要的 API 密钥"
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

pip install -q -r requirements.txt

# 数据库迁移
python manage.py migrate --noinput

echo "✅ Claudio AI DJ 系统已启动"
echo ""

echo "════════════════════════════════════════════"
echo "🎵 所有服务已成功启动！"
echo "════════════════════════════════════════════"
echo ""
echo "📡 服务地址:"
echo "  • 网易 API:     http://localhost:3000"
echo "  • Claudio DJ:   http://localhost:8000"
echo "  • 管理后台:     http://localhost:8000/admin"
echo "  • API 文档:     http://localhost:8000/api"
echo "  • WebSocket:    ws://localhost:8000/ws/chat/{user_id}/"
echo ""
echo "📖 访问管理后台:"
echo "  用户名: admin"
echo "  密码: (运行 python manage.py changepassword admin 修改)"
echo ""
echo "🛑 停止服务:"
echo "  kill $NETEASE_PID  # 停止网易 API"
echo "  Ctrl+C             # 停止 Claudio DJ"
echo ""

# 启动 Django 开发服务器
echo "启动 Daphne WebSocket 服务器..."
daphne -b 0.0.0.0 -p 8000 config.asgi:application

# 清理
trap "kill $NETEASE_PID 2>/dev/null || true" EXIT
