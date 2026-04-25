#!/bin/bash

# Claudio AI DJ 系统 - 极速启动脚本
# 创建完整项目并启动所有服务

set -e

echo "╔════════════════════════════════════════────╗"
echo "║   🎵 Claudio AI DJ 系统 - 极速启动 🎵    ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# 检查 Python
echo "✓ 检查 Python..."
python --version

# 显示项目位置
echo ""
echo "📂 项目位置："
echo "  • DJ AI 系统:     /workspaces/dj-ai"
echo "  • 网易 API:      /workspaces/netease-api-mock"
echo ""

# 显示快速命令
echo "🚀 启动命令："
echo ""
echo "【方案 1】本地快速启动 (推荐新手)"
echo "  终端 1:"
echo "    cd /workspaces/netease-api-mock && ./run.sh"
echo ""
echo "  终端 2:"
echo "    cd /workspaces/dj-ai"
echo "    cp .env.example .env  # 首次运行"
echo "    # 编辑 .env 填入 CLAUDE_API_KEY"
echo "    python -m venv venv"
echo "    source venv/bin/activate"
echo "    pip install -r requirements.txt"
echo "    python manage.py migrate"
echo "    daphne -b 0.0.0.0 -p 8000 config.asgi:application"
echo ""
echo "【方案 2】一键启动脚本"
echo "  cd /workspaces/netease-api-mock && ./start-full-system.sh"
echo ""
echo "【方案 3】Docker Compose"
echo "  cd /workspaces/netease-api-mock && docker-compose -f docker-compose-full.yml up"
echo ""

echo "📡 服务地址："
echo "  • 网易 API:       http://localhost:3000"
echo "  • Claudio DJ:     http://localhost:8000"
echo "  • Admin 后台:     http://localhost:8000/admin"
echo "  • WebSocket:      ws://localhost:8000/ws/chat/{user_id}/"
echo ""

echo "📝 关键步骤："
echo "  1️⃣  编辑 /workspaces/dj-ai/.env"
echo "     - 设置 CLAUDE_API_KEY (必需！)"
echo "     - NETEASE_API_URL=http://localhost:3000"
echo ""
echo "  2️⃣  初始化数据库"
echo "     cd /workspaces/dj-ai"
echo "     python manage.py migrate"
echo "     python manage.py createsuperuser"
echo ""
echo "  3️⃣  验证服务"
echo "     curl http://localhost:3000/health      # 网易 API"
echo "     curl http://localhost:8000/api         # Claudio"
echo ""

echo "📚 文档："
echo "  • 完整部署指南: /workspaces/DEPLOYMENT_GUIDE.md"
echo "  • 快速参考:     /workspaces/dj-ai/QUICKSTART.md"
echo "  • 开发指南:     /workspaces/dj-ai/DEVELOPMENT.md"
echo ""

echo "╔════════════════════════════════════════════╗"
echo "║  选择上面的启动方案之一开始使用！          ║"
echo "╚════════════════════════════════════════════╝"
