# 网易云音乐 API 模拟服务

这是为 Claudio AI DJ 系统创建的网易云音乐 API 本地模拟服务。

> 原官方 [NeteaseCloudMusicApi](https://github.com/Binaryify/NeteaseCloudMusicApi) 已因版权问题停止维护。

## 快速开始

### 1. 启动服务

```bash
cd /workspaces/netease-api-mock
chmod +x run.sh
./run.sh
```

或手动启动：

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

服务将在 `http://localhost:3000` 启动

### 2. 验证服务

```bash
curl http://localhost:3000/health
```

### 3. 在 Claudio 中配置

编辑 `/workspaces/dj-ai/.env`：

```
NETEASE_API_URL=http://localhost:3000
```

## 可用端点

| 端点 | 方法 | 说明 | 参数 |
|-----|------|------|------|
| `/search` | GET | 搜索歌曲 | `keywords`, `limit` |
| `/song/url` | GET | 获取歌曲直链 | `id` |
| `/lyric` | GET | 获取歌词 | `id` |
| `/recommend/songs` | GET | 获取推荐 | `songs`, `limit` |
| `/playlist/detail` | GET | 获取播放列表 | `id` |
| `/artist` | GET | 获取艺术家信息 | `id` |
| `/health` | GET | 健康检查 | - |

## 使用示例

### 搜索歌曲

```bash
curl "http://localhost:3000/search?keywords=追光者&limit=10"
```

响应：
```json
{
  "result": {
    "songs": [
      {
        "id": 1001,
        "name": "追光者",
        "artist": "昨日宇宙",
        "album": "综艺",
        "duration": 240000
      }
    ],
    "songCount": 1
  }
}
```

### 获取歌曲直链

```bash
curl "http://localhost:3000/song/url?id=1001"
```

### 获取推荐歌曲

```bash
curl "http://localhost:3000/recommend/songs?limit=5"
```

## 架构

这是一个轻量级的 Flask 应用，提供了网易云音乐 API 的基本功能模拟：

- 📦 搜索和推荐算法
- 🎵 歌曲元数据管理
- 🔗 直链生成
- 📝 歌词获取

## 注意事项

- 这是一个**模拟服务**，不能获取真实的音乐文件
- 所有返回的 URL 都是模拟的
- 可以扩展 `MOCK_SONGS` 数据库添加更多歌曲

## 与 Claudio 集成

Claudio 的 `NetEaseCloudMusicClient` 会自动与这个服务通信：

```python
from claudio.integrations.clients import NetEaseCloudMusicClient

client = NetEaseCloudMusicClient()
results = client.search_songs("追光者")
```

## 生产环境

在生产环境中，你可能需要：

1. 使用真实的网易云音乐 API（需要授权）
2. 部署成 Docker 容器
3. 添加缓存层
4. 实现速率限制

## 相关资源

- [Claudio AI DJ 系统](../dj-ai)
- [Flask 文档](https://flask.palletsprojects.com/)
- [网易云音乐 API 文档](https://binaryify.github.io/NeteaseCloudMusicApi)

## 许可证

MIT
