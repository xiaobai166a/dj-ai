# Claudio AI DJ 系统

一个基于 Django + Claude AI + 网易云音乐的个性化 DJ 系统。

## 系统架构

### 第一层：外部上下文
- **USER 模块**: 用户品味语料（taste.md, routines.md 等）
- **BRAIN 模块**: Claude AI 集成
- **MUSIC 模块**: 网易云音乐 API
- **VOICE-I/O 模块**: Fish TTS、Feishu、Weather、UPnP 等集成

### 第二层：本地大脑
- **路由器（Router）**: 意图分类
- **上下文（Context）**: 提示词组装
- **Claude 适配器**: AI 大脑接口
- **调度器（Scheduler）**: 节律调度
- **TTS 管线**: 语音合成
- **状态数据库**: 跨重启持久化

### 第三层：运行时聚合
- **上下文窗口**: 6 层 prompt 组装
- **模型**: Claude 前向过程

## 快速开始

### 1. 环境配置

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入必要的 API 密钥
vim .env
```

### 2. 安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 初始化数据库

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 4. 启动服务

#### 开发模式
```bash
# WebSocket 支持 (推荐)
daphne -b 0.0.0.0 -p 8000 config.asgi:application

# 或传统 WSGI 模式
python manage.py runserver
```

#### Docker 方式
```bash
docker-compose up
```

### 5. 访问系统

- 管理后台: http://localhost:8000/admin
- API: http://localhost:8000/api
- WebSocket: ws://localhost:8000/ws/chat/{user_id}/

## API 端点

### 聊天
- `POST /api/chat/send_message/` - 发送消息
- `GET /api/chat/history/` - 获取聊天历史

### 音乐
- `POST /api/music/search/` - 搜索音乐
- `GET /api/music/recommend/` - 获取推荐

### 播放历史
- `POST /api/plays/record_play/` - 记录播放
- `GET /api/plays/recent/` - 获取最近播放

### 心情
- `POST /api/moods/report_mood/` - 上报心情
- `GET /api/moods/mood_trend/` - 心情趋势

### 调度
- `POST /api/scheduler/schedule_daily/` - 安排每日任务
- `GET /api/scheduler/pending_tasks/` - 获取待执行任务
- `POST /api/scheduler/execute_task/` - 执行任务

## WebSocket 连接

### 聊天通道
```
ws://localhost:8000/ws/chat/{user_id}/

请求格式:
{
  "message": "用户输入",
  "environment": {
    "weather": "晴天",
    "temperature": 25,
    "time_of_day": "morning"
  }
}

响应格式:
{
  "type": "response",
  "say": "DJ的回复",
  "play": [...],
  "reasoning": "推理过程",
  "route_intent": "意图"
}
```

### 播放器通道
```
ws://localhost:8000/ws/player/{user_id}/

搜索请求:
{
  "action": "search",
  "query": "搜索词"
}

播放请求:
{
  "action": "play",
  "song_id": 12345
}
```

## 用户文件结构

在 `/user_context/` 目录下创建用户相关文件：

```
user_context/
├── {user_id}_taste.md        # 用户品味档案
└── {user_id}_routines.md     # 用户日常例程
```

## 配置项目

### 必需的 API 密钥

1. **CLAUDE_API_KEY**: 从 Anthropic 获取
2. **NETEASE_API_URL**: 网易云音乐 API 代理服务器
3. **FISH_TTS_KEY**: Fish Audio TTS 服务密钥
4. **FEISHU_APP_ID/SECRET**: 飞书应用凭证
5. **WEATHER_API_KEY**: 天气 API 密钥

## 开发指南

### 添加新的意图类型

编辑 `claudio/brain/router.py`:

```python
new_keywords = ['关键词1', '关键词2']

if any(kw in input_lower for kw in new_keywords):
    return {
        'intent': IntentType.NEW_INTENT,
        'data': {...},
        'confidence': 0.7,
        'should_use_claude': True/False
    }
```

### 自定义 DJ 人设

编辑 `claudio/prompts/dj-persona.md`

### 集成新服务

在 `claudio/integrations/clients.py` 中添加新的客户端类

## 数据库模型

- **UserProfile**: 用户档案
- **ChatMessage**: 聊天消息
- **PlayHistory**: 播放历史
- **MoodRecord**: 心情记录
- **DJState**: DJ 状态
- **ScheduledTask**: 定时任务
- **TTSCache**: TTS 缓存

## 故障排除

### WebSocket 连接失败
- 确保使用 Daphne 服务器而非 Django 开发服务器
- 检查 CORS 配置

### Claude API 错误
- 验证 API 密钥正确性
- 检查网络连接

### 音乐 API 无法连接
- 确保网易云音乐 API 代理服务运行中
- 检查 NETEASE_API_URL 配置

## 许可证

MIT

## 贡献

欢迎提交 Pull Request！