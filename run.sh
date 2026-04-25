#!/usr/bin/env bash

# Claudio AI DJ 开发服务器启动脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🎵 Claudio AI DJ 系统${NC}"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate || . venv/Scripts/activate

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}创建 .env 文件...${NC}"
    cp .env.example .env
    echo -e "${RED}⚠️  请编辑 .env 文件并填入必要的 API 密钥${NC}"
fi

# 安装依赖
echo -e "${YELLOW}检查并安装依赖...${NC}"
pip install -r requirements.txt > /dev/null

# 数据库迁移
echo -e "${YELLOW}执行数据库迁移...${NC}"
python manage.py migrate

# 收集静态文件
echo -e "${YELLOW}收集静态文件...${NC}"
python manage.py collectstatic --noinput

echo ""
echo -e "${GREEN}✅ 系统已就绪！${NC}"
echo ""
echo -e "${YELLOW}启动选项：${NC}"
echo "1. WebSocket 支持 (推荐):"
echo "   daphne -b 0.0.0.0 -p 8000 config.asgi:application"
echo ""
echo "2. 传统 WSGI 模式:"
echo "   python manage.py runserver"
echo ""
echo "3. Docker 方式:"
echo "   docker-compose up"
echo ""
echo -e "${GREEN}访问地址：${NC}"
echo "  管理后台: http://localhost:8000/admin"
echo "  API: http://localhost:8000/api"
echo ""
echo -e "${YELLOW}要启动服务，请选择上面的一个命令并执行。${NC}"
