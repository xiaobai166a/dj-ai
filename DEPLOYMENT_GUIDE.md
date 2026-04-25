# Claudio AI DJ 系统 - 完整部署指南

这份指南说明如何同时运行网易云音乐 API 模拟服务和 Claudio AI DJ 系统。

## 📁 项目结构

```
/workspaces/
├── dj-ai/                      # Claudio AI DJ 系统
│   ├── claudio/
│   ├── config/
│   ├── manage.py
│   ├── requirements.txt
│   └── .env
│
└── netease-api-mock/           # 网易云音乐 API 模拟服务
    ├── app.py
    ├── requirements.txt
    ├── Dockerfile
    └── docker-compose-full.yml
```

## 🚀 快速启动（推荐）

### 方案 1: 本地启动 (最简单)

#### 终端 1 - 网易 API 服务

```bash
cd /workspaces/netease-api-mock
chmod +x run.sh
./run.sh
```

输出应该显示：
```
🎵 网易云音乐 API 模拟服务启动在 http://localhost:3000
```

#### 终端 2 - Claudio DJ 系统

```bash
cd /workspaces/dj-ai
# 首次运行
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 配置 .env
cp .env.example .env
# 编辑 .env，确保设置:
# NETEASE_API_URL=http://localhost:3000

# 数据库迁移
python manage.py migrate
python manage.py createsuperuser

# 启动
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### 方案 2: 一键启动脚本

```bash
cd /workspaces/netease-api-mock
chmod +x start-full-system.sh
./start-full-system.sh
```

这会同时启动两个服务。

### 方案 3: Docker Compose (完全隔离)

```bash
cd /workspaces/netease-api-mock
docker-compose -f docker-compose-full.yml up
```

## 📡 验证服务

### 1. 检查网易 API 服务

```bash
curl http://localhost:3000/health
```

期望响应：
```json
{
  "status": "ok",
  "timestamp": "2026-04-25T...",
  "service": "Netease Cloud Music API Mock"
}
```

### 2. 检查 Claudio DJ 系统

```bash
curl http://localhost:8000/api/
```

### 3. 测试集成

在 Claudio 中搜索音乐：

```bash
curl -X POST http://localhost:8000/api/music/search/ \
  -H "Content-Type: application/json" \
  -d '{"query": "追光者", "limit": 10}'
```

## 🌐 访问地址

| 服务 | URL | 说明 |
|-----|-----|------|
| 网易 API | http://localhost:3000 | 音乐 API 服务 |
| Claudio DJ API | http://localhost:8000/api | REST API 列表 |
| 管理后台 | http://localhost:8000/admin | Django Admin |
| WebSocket 聊天 | ws://localhost:8000/ws/chat/{user_id}/ | 实时对话 |
| WebSocket 播放器 | ws://localhost:8000/ws/player/{user_id}/ | 播放器控制 |

## 🔧 配置 .env

编辑 `/workspaces/dj-ai/.env`：

```dotenv
# Django 基础
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# 数据库（开发默认 SQLite）
DATABASE_URL=sqlite:///db.sqlite3

# 跨域
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Claude AI - 必需！
CLAUDE_API_KEY=your_claude_api_key_here

# 网易云音乐 API - 本地模拟服务
NETEASE_API_URL=http://localhost:3000

# Fish Audio TTS (可选)
FISH_TTS_KEY=your_fish_tts_key_here

# 飞书集成 (可选)
FEISHU_APP_ID=your_feishu_app_id
FEISHU_APP_SECRET=your_feishu_app_secret

# 天气 API (可选)
WEATHER_API_KEY=your_weather_api_key

# Redis (可选，开发时不需要)
REDIS_URL=redis://localhost:6379/0
```

## 📝 使用示例

### 1. 通过 REST API 聊天

```bash
curl -X POST http://localhost:8000/api/chat/send_message/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "message": "播放一些舒缓的音乐",
    "environment": {
      "weather": "晴天",
      "time_of_day": "evening"
    }
  }'
```

### 2. 通过 WebSocket 实时聊天 (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat/user123/');

ws.onopen = () => {
  ws.send(JSON.stringify({
    message: '我想听摇滚音乐',
    environment: { weather: 'sunny' }
  }));
};

ws.onmessage = (event) => {
  const response = JSON.parse(event.data);
  console.log('DJ:', response.say);
  console.log('歌曲:', response.play);
};
```

### 3. 创建用户档案

创建 `/workspaces/dj-ai/user_context/user123_taste.md`：

```markdown
# 我的音乐品味

## 喜爱风格
- 摇滚
- 爵士
- 民谣

## 喜爱艺术家
- Pink Floyd
- 许巍
- Miles Davis

## 回避
- 极端金属
```

### 4. 获取音乐推荐

```bash
curl http://localhost:8000/api/music/recommend/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'
```

## 🛠️ 常见问题

### Q: 网易 API 无法连接？

**A:** 检查：
```bash
# 1. 服务是否运行
curl http://localhost:3000/health

# 2. .env 配置
grep NETEASE_API_URL /workspaces/dj-ai/.env

# 3. 查看日志
tail -f /workspaces/netease-api-mock/netease-api.log
```

### Q: Claude API 密钥错误？

**A:** 
1. 访问 [Anthropic Console](https://console.anthropic.com)
2. 创建/复制 API 密钥
3. 编辑 `/workspaces/dj-ai/.env` 中的 `CLAUDE_API_KEY`

### Q: WebSocket 连接失败？

**A:**
1. 确保使用 Daphne 而非 Django 开发服务器
2. 检查防火墙设置
3. 验证 CORS 配置

### Q: 数据库迁移卡住？

**A:**
```bash
cd /workspaces/dj-ai
python manage.py migrate --noinput
python manage.py migrate claudio.core
```

### Q: 忘记 Admin 密码？

**A:**
```bash
cd /workspaces/dj-ai
python manage.py changepassword admin
```

## 🐳 Docker 高级用法

### 构建镜像

```bash
# Claudio DJ
cd /workspaces/dj-ai
docker build -t claudio:latest .

# 网易 API
cd /workspaces/netease-api-mock
docker build -t netease-api:latest .
```

### 运行容器

```bash
# 网易 API
docker run -p 3000:3000 netease-api:latest

# Claudio DJ
docker run -p 8000:8000 \
  -e NETEASE_API_URL=http://host.docker.internal:3000 \
  -e CLAUDE_API_KEY=your_key \
  claudio:latest
```

### 使用 docker-compose

```bash
cd /workspaces/netease-api-mock
docker-compose -f docker-compose-full.yml up --build
```

## 📊 监控和日志

### 查看网易 API 日志

```bash
tail -f /workspaces/netease-api-mock/netease-api.log
```

### 查看 Claudio 日志

```bash
# Django 日志（如果配置了）
tail -f /workspaces/dj-ai/logs/claudio.log

# 或实时查看标准输出
# (Daphne 运行在前台会直接显示)
```

### 使用 Django 管理后台

1. 访问 http://localhost:8000/admin
2. 登录 (用户名: admin)
3. 查看：
   - 聊天消息
   - 播放历史
   - 心情记录
   - 定时任务
   - DJ 状态

## ⚙️ 生产部署

### 1. 环境配置

```bash
# .env 生产配置
SECRET_KEY=generate-a-random-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
DATABASE_URL=postgresql://user:pass@db_host/dbname
REDIS_URL=redis://redis_host:6379/0
```

### 2. 使用 Gunicorn

```bash
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### 3. 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 4. Systemd 服务

创建 `/etc/systemd/system/claudio-dj.service`:

```ini
[Unit]
Description=Claudio AI DJ System
After=network.target

[Service]
Type=notify
User=claudio
WorkingDirectory=/workspaces/dj-ai
Environment="PATH=/workspaces/dj-ai/venv/bin"
ExecStart=/workspaces/dj-ai/venv/bin/daphne -b 0.0.0.0 -p 8000 config.asgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

启动：
```bash
sudo systemctl start claudio-dj
sudo systemctl enable claudio-dj
```

## 📚 更多资源

- [Claudio 项目文档](../dj-ai/README.md)
- [Claudio 开发指南](../dj-ai/DEVELOPMENT.md)
- [Claudio 快速参考](../dj-ai/QUICKSTART.md)
- [网易 API Mock 服务](./README.md)

## 🆘 获取帮助

1. 检查日志输出
2. 验证网络连接
3. 确保所有 API 密钥正确
4. 查看项目 README 和 DEVELOPMENT.md

---

**祝你使用愉快！🎵**
