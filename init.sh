#!/usr/bin/env bash
set -e

echo "🎵 Claudio AI DJ 系统初始化..."

# 检查 Python 版本
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version"

# 安装依赖
echo "📦 安装依赖..."
pip install -r requirements.txt

# 创建超级用户
echo "🔐 创建超级用户..."
python manage.py createsuperuser --noinput --username admin --email admin@claudio.local || true

# 数据库迁移
echo "🗄️  数据库迁移..."
python manage.py migrate

# 收集静态文件
echo "📁 收集静态文件..."
python manage.py collectstatic --noinput

echo "✅ 初始化完成！"
echo ""
echo "运行开发服务器："
echo "  python manage.py runserver"
echo ""
echo "或使用 Daphne 运行 ASGI 服务器："
echo "  daphne -b 0.0.0.0 -p 8000 config.asgi:application"
echo ""
echo "访问管理后台："
echo "  http://localhost:8000/admin"
echo ""
echo "API 文档："
echo "  http://localhost:8000/api"
