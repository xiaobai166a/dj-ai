# Claudio AI DJ - 快速参考指南

## 🎵 系统概述

Claudio 是一个基于 Claude AI 和网易云音乐的个性化 DJ 系统。系统自动根据用户的品味、心情和日程推荐音乐。

## 🚀 快速开始 (5 分钟)

### 1️⃣ 环境配置
```bash
cp .env.example .env
# 编辑 .env 填入 API 密钥
```

### 2️⃣ 安装
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

### 3️⃣ 启动
```bash
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### 4️⃣ 访问
- 管理后台: http://localhost:8000/admin
- API 列表: http://localhost:8000/api

## 📡 API 使用示例

### 发送聊天消息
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

### 搜索音乐
```bash
curl -X POST http://localhost:8000/api/music/search/ \
  -H "Content-Type: application/json" \
  -d '{
    "query": "追光者",
    "limit": 10
  }'
```

### 上报心情
```bash
curl -X POST http://localhost:8000/api/moods/report_mood/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "mood": "happy",
    "confidence": 0.8,
    "context": "今天工作进展不错"
  }'
```

## 🔌 WebSocket 连接示例

### JavaScript 客户端
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat/user123/');

ws.onopen = () => {
  ws.send(JSON.stringify({
    message: '播放摇滚音乐',
    environment: { weather: 'sunny', time_of_day: 'morning' }
  }));
};

ws.onmessage = (event) => {
  const response = JSON.parse(event.data);
  console.log('DJ说:', response.say);
  console.log('推荐歌曲:', response.play);
};
```

### Python 客户端
```python
import websocket
import json

ws = websocket.create_connection('ws://localhost:8000/ws/chat/user123/')

message = {
  'message': '我想听一些放松的音乐',
  'environment': {'weather': 'rainy', 'time_of_day': 'evening'}
}

ws.send(json.dumps(message))
response = json.loads(ws.recv())
print(f"DJ: {response['say']}")
print(f"播放: {response['play']}")

ws.close()
```

## 📁 创建用户档案

### 品味档案 (user_context/{user_id}_taste.md)
```markdown
# 我的音乐品味

## 喜爱风格
- 摇滚
- 爵士
- 民谣

## 喜爱艺术家
- Pink Floyd
- Miles Davis
- 许巍

## 时间偏好
- 上班: 背景音乐
- 运动: 高能量
- 睡觉: 舒缓
```

### 日程例程 (user_context/{user_id}_routines.md)
```markdown
# 我的日程

## 07:00 起床
- 推荐: 高能量音乐

## 09:00-17:00 工作
- 推荐: 轻音乐背景

## 18:00 运动
- 推荐: 摇滚/电子
```

## 🛠️ 常见操作

### 查看聊天历史
```bash
curl http://localhost:8000/api/chat/history/?user_id=user123&limit=20
```

### 查看最近播放
```bash
curl http://localhost:8000/api/plays/recent/?user_id=user123&limit=10
```

### 查看心情趋势
```bash
curl http://localhost:8000/api/moods/mood_trend/?user_id=user123
```

### 获取音乐推荐
```bash
curl http://localhost:8000/api/music/recommend/?user_id=user123&limit=10
```

### 安排每日任务
```bash
curl -X POST http://localhost:8000/api/scheduler/schedule_daily/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'
```

### 查看待执行任务
```bash
curl http://localhost:8000/api/scheduler/pending_tasks/?user_id=user123
```

## 🔐 Admin 用户管理

```bash
# 创建超级用户
python manage.py createsuperuser

# 管理后台访问
http://localhost:8000/admin
```

## 🐳 Docker 快速启动

```bash
# 构建并启动所有服务
docker-compose up

# 在另一个终端执行初始化
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

## 📊 数据模型

| 模型 | 说明 |
|-----|------|
| UserProfile | 用户基本信息 |
| ChatMessage | 对话记录 |
| PlayHistory | 播放历史 |
| MoodRecord | 心情记录 |
| DJState | DJ 当前状态 |
| ScheduledTask | 定时任务 |
| TTSCache | 语音合成缓存 |

## 🎯 自动化任务时间表

- **07:00**: 早上规划
- **09:00**: 早间简报
- **12:00**: 中午心情检查
- **18:00**: 晚间心情检查

## 🔧 体系结构

```
用户输入
   ↓
[Router] - 意图识别
   ↓
? 是否使用 Claude
   ├─ 是 → [Context Assembly] → [Claude AI] → 生成回复
   └─ 否 → 直接处理 (音乐搜索等)
   ↓
[Scheduler] - 检查待执行任务
   ↓
[Output] - Say, Play, Reason, Segue
   ↓
[WebSocket/REST] - 发送给客户端
```

## 🐛 故障排查

### WebSocket 连接失败
- ❌ 使用 `python manage.py runserver`
- ✅ 改用 `daphne`

### Claude API 错误
- 检查 `CLAUDE_API_KEY` 是否正确
- 检查网络连接

### 音乐 API 无法连接
- 确保网易云音乐 API 代理在运行
- 检查 `NETEASE_API_URL` 配置

## 📚 更多信息

查看源代码中的详细文档：
- [DJ 人设定义](claudio/prompts/dj-persona.md)
- [用户档案示例](user_context/)
- [API 文档](README.md)

## 📝 配置必需的 API 密钥

| 密钥 | 来源 |
|-----|------|
| CLAUDE_API_KEY | https://console.anthropic.com |
| NETEASE_API_URL | 网易云音乐 API 代理 |
| FISH_TTS_KEY | https://www.fish.audio |
| FEISHU 凭证 | 飞书开放平台 |
| WEATHER_API_KEY | WeatherAPI 或类似服务 |

---

**需要帮助？** 查看 README.md 了解更多细节！
