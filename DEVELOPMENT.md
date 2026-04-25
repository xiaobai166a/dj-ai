# Claudio AI DJ 系统 - 开发指南

本文档说明如何扩展和定制 Claudio 系统。

## 项目结构说明

```
dj-ai/
├── config/                  # Django 配置
├── claudio/                 # 主应用
│   ├── core/               # 核心模型和admin
│   ├── brain/              # AI 大脑模块
│   │   ├── router.py       # 意图路由
│   │   ├── context.py      # 上下文组装
│   │   ├── claude.py       # Claude 适配器
│   │   └── scheduler.py    # 任务调度
│   ├── api/                # REST/WebSocket API
│   ├── integrations/       # 外部服务集成
│   ├── prompts/            # 提示词模板
│   └── utils/              # 工具函数
├── user_context/           # 用户档案
├── requirements.txt        # Python 依赖
└── manage.py              # Django 管理脚本
```

## 核心概念

### 1. 意图路由 (Intent Routing)

在 `claudio/brain/router.py` 中定义意图类型和路由规则。

#### 添加新意图类型

```python
# 1. 在 IntentType 枚举中添加新类型
class IntentType(Enum):
    WEATHER = "weather"
    ALARM = "alarm"  # 新增

# 2. 在 Router.route() 中添加检测逻辑
ALARM_KEYWORDS = ['闹钟', '提醒', '定时']

if any(kw in input_lower for kw in ALARM_KEYWORDS):
    return {
        'intent': IntentType.ALARM,
        'data': {'query': user_input},
        'confidence': 0.8,
        'should_use_claude': True
    }
```

### 2. 上下文组装 (Context Assembly)

在 `claudio/brain/context.py` 中管理提示词组装。

#### 添加新的上下文层

```python
class ContextAssembler:
    @staticmethod
    def assemble_context(user_id: str, user_input: str, environment: dict) -> str:
        # ... 现有代码 ...
        
        # 7. 新增上下文层：活动
        activity_context = ContextAssembler._get_current_activity(user_id)
        if activity_context:
            fragments.append(f"### 当前活动\n{activity_context}")
        
        return "\n\n".join(fragments)
    
    @staticmethod
    def _get_current_activity(user_id: str) -> str:
        # 自定义逻辑
        return "正在工作"
```

### 3. Claude 适配器 (Claude Adapter)

在 `claudio/brain/claude.py` 中管理 Claude 集成。

#### 修改响应格式

```python
class ClaudeAdapter:
    @staticmethod
    def _parse_response(response_text: str) -> Dict[str, Any]:
        # 根据需要修改响应格式
        # 例如添加更多字段
        result = {
            'say': '',
            'play': [],
            'reason': '',
            'segue': '',
            'actions': [],
            'metadata': {},  # 新增
        }
        # ... 解析逻辑 ...
        return result
```

### 4. 调度任务 (Scheduler)

在 `claudio/brain/scheduler.py` 中管理自动化任务。

#### 添加新任务类型

```python
class Scheduler:
    @staticmethod
    def execute_task(task: ScheduledTask) -> dict:
        # ... 现有代码 ...
        
        elif task.task_type == 'workout':
            result['output'] = Scheduler._execute_workout_routine(task.user_id)
    
    @staticmethod
    def _execute_workout_routine(user_id: str) -> dict:
        return {
            'title': '运动时间到',
            'message': '该出去运动了！推荐一些节奏感强的歌曲',
            'playlist': 'energetic'
        }
```

## API 扩展

### 添加新的 ViewSet

```python
# claudio/api/views.py

class CustomViewSet(viewsets.ViewSet):
    """自定义功能API"""
    
    @action(detail=False, methods=['post'])
    def custom_action(self, request):
        """处理自定义请求"""
        # 实现逻辑
        return Response({'status': 'ok'})
```

### 注册到路由

```python
# claudio/api/urls.py

router.register(r'custom', CustomViewSet, basename='custom')
```

## 数据模型扩展

### 添加新的数据库模型

```python
# claudio/core/models.py

class UserPreference(models.Model):
    """用户偏好"""
    user_id = models.CharField(max_length=255)
    preference_key = models.CharField(max_length=100)
    preference_value = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [models.Index(fields=['user_id', 'preference_key'])]
```

然后在 admin.py 中注册：

```python
@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'preference_key', 'created_at')
```

## 外部集成

### 添加新的服务客户端

```python
# claudio/integrations/clients.py

class SpotifyClient:
    """Spotify API 客户端"""
    
    def __init__(self):
        self.api_key = settings.SPOTIFY_API_KEY
    
    def search_playlist(self, query: str) -> List[Dict]:
        """搜索播放列表"""
        # 实现逻辑
        return []
    
    def get_recommendations(self, seed_artists: List[str]) -> List[Dict]:
        """获取推荐"""
        return []
```

然后在视图中使用：

```python
# claudio/api/views.py

spotify_client = SpotifyClient()
playlists = spotify_client.search_playlist("summer vibes")
```

## WebSocket 扩展

### 添加新的消费者

```python
# claudio/api/consumers.py

class NotificationConsumer(AsyncWebsocketConsumer):
    """通知 WebSocket 消费者"""
    
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        await self.channel_layer.group_add(
            f'notifications_{self.user_id}',
            self.channel_name
        )
        await self.accept()
    
    async def receive(self, text_data):
        # 处理通知逻辑
        pass
```

注册路由：

```python
# claudio/api/routing.py

websocket_urlpatterns = [
    # ... 现有路由 ...
    re_path(r'ws/notifications/(?P<user_id>\w+)/$', consumers.NotificationConsumer.as_asgi()),
]
```

## DJ 人设定制

编辑 `claudio/prompts/dj-persona.md` 来自定义 DJ 的行为和语气。

### 人设构成

```markdown
# 自定义 DJ 人设

## 个性特征
- 描述 DJ 的性格

## 核心责任
- 定义主要职能

## 交互方式
- 定义与用户的交互方式

## 特殊场景
- 定义在特定时间或情况下的行为
```

## 测试

### 单元测试示例

```python
# tests/test_router.py

from django.test import TestCase
from claudio.brain.router import Router, IntentType

class RouterTestCase(TestCase):
    def test_music_intent(self):
        result = Router.route("播放摇滚音乐")
        self.assertEqual(result['intent'], IntentType.MUSIC_SEARCH)
        self.assertGreater(result['confidence'], 0.5)
    
    def test_weather_intent(self):
        result = Router.route("今天天气如何")
        self.assertEqual(result['intent'], IntentType.WEATHER)
```

### 集成测试

```python
# tests/test_api.py

from rest_framework.test import APITestCase
from django.urls import reverse

class ChatAPITestCase(APITestCase):
    def test_send_message(self):
        url = reverse('chat-send-message')
        response = self.client.post(url, {
            'user_id': 'test_user',
            'message': 'Hello'
        })
        self.assertEqual(response.status_code, 200)
```

运行测试：
```bash
python manage.py test
```

## 性能优化

### 缓存优化

```python
# 在 settings.py 中使用 Redis 缓存
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# 在模型上使用缓存
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # 5分钟缓存
def get_recommendations(request):
    pass
```

### 数据库优化

```python
# 使用 select_related 和 prefetch_related
messages = ChatMessage.objects.select_related('user').all()

# 添加索引
class ChatMessage(models.Model):
    class Meta:
        indexes = [
            models.Index(fields=['user_id', '-created_at']),
        ]
```

## 部署

### 环境变量

```bash
# 生产环境 .env
DEBUG=False
SECRET_KEY=your-secret-key-production
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379/0
```

### Docker 部署

```bash
# 构建镜像
docker build -t claudio:latest .

# 运行
docker run -p 8000:8000 \
  -e CLAUDE_API_KEY=your_key \
  --env-file .env \
  claudio:latest
```

### 生产清单

- [ ] 设置 DEBUG=False
- [ ] 更改 SECRET_KEY
- [ ] 配置 ALLOWED_HOSTS
- [ ] 设置强大的数据库密码
- [ ] 启用 HTTPS/SSL
- [ ] 配置日志
- [ ] 设置错误报告（Sentry 等）
- [ ] 定期备份数据库

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 常见问题

### Q: 如何添加新的外部服务？
A: 在 `claudio/integrations/clients.py` 中创建新的客户端类，实现必要的方法，然后在视图中使用。

### Q: 如何自定义用户心情分析？
A: 编辑 `claudio/brain/scheduler.py` 中的 `MoodAnalyzer` 类，修改关键词和分析逻辑。

### Q: 如何添加新的定时任务？
A: 在 `Scheduler.execute_task()` 中添加新的任务类型和对应的执行方法。

### Q: 如何扩展 DJ 回复格式？
A: 在 `ClaudeAdapter._parse_response()` 中修改解析逻辑和返回的数据结构。

## 资源链接

- [Django 文档](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django Channels](https://channels.readthedocs.io/)
- [Claude AI API](https://anthropic.com/)
- [网易云音乐 API](https://github.com/Binaryify/NeteaseCloudMusicApi)

---

祝你开发愉快！🎵
