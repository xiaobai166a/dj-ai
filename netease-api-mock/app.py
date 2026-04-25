"""
网易云音乐 API 本地模拟服务
用于开发和测试 Claudio 系统
"""

from flask import Flask, request, jsonify
import json
from datetime import datetime
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# 模拟歌曲数据库
MOCK_SONGS = [
    {
        "id": 1001,
        "name": "追光者",
        "artist": "昨日宇宙",
        "album": "综艺",
        "duration": 240000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
    {
        "id": 1002,
        "name": "光年之外",
        "artist": "邓紫棋",
        "album": "光年之外",
        "duration": 244000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
    {
        "id": 1003,
        "name": "起风了",
        "artist": "买辣椒也用券",
        "album": "起风了",
        "duration": 286000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
    {
        "id": 1004,
        "name": "Bohemian Rhapsody",
        "artist": "Queen",
        "album": "A Night at the Opera",
        "duration": 354000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
    {
        "id": 1005,
        "name": "Moonlight Sonata",
        "artist": "Ludwig van Beethoven",
        "album": "Classical",
        "duration": 480000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
    {
        "id": 1006,
        "name": "Summer of Love",
        "artist": "Various Artists",
        "album": "Chill Vibes",
        "duration": 210000,
        "cover": "https://p1.music.126.net/xxx.jpg"
    },
]

@app.route('/search', methods=['GET'])
def search():
    """搜索歌曲"""
    keywords = request.args.get('keywords', '')
    limit = int(request.args.get('limit', 20))
    
    if not keywords:
        return jsonify({'result': {'songs': []}})
    
    # 简单的模糊搜索
    keyword_lower = keywords.lower()
    results = [
        song for song in MOCK_SONGS
        if keyword_lower in song['name'].lower() or keyword_lower in song['artist'].lower()
    ][:limit]
    
    logging.info(f"搜索: {keywords} -> {len(results)} 结果")
    
    return jsonify({
        'result': {
            'songs': results,
            'songCount': len(results)
        }
    })

@app.route('/song/url', methods=['GET'])
def song_url():
    """获取歌曲直链"""
    song_id = request.args.get('id', type=int)
    
    # 返回模拟的直链
    mock_url = f"https://music.example.com/music_{song_id}.mp3"
    
    logging.info(f"获取歌曲 {song_id} 的直链")
    
    return jsonify({
        'data': [
            {
                'id': song_id,
                'url': mock_url,
                'br': 320000,
                'size': 10000000
            }
        ]
    })

@app.route('/lyric', methods=['GET'])
def get_lyric():
    """获取歌词"""
    song_id = request.args.get('id', type=int)
    
    # 模拟歌词
    mock_lyrics = """[00:00.00]追光者
[00:05.00]作词：唐恬
[00:10.00]作曲：钱雷

[00:15.00]你说你也曾迷茫过
[00:20.00]怎样才能找准了方向
[00:25.00]你说你也曾黑夜里
[00:30.00]摸索不到光

[00:35.00]追光者 追光者
[00:40.00]不惧逆风去追光
"""
    
    logging.info(f"获取歌曲 {song_id} 的歌词")
    
    return jsonify({
        'lrc': {
            'lyric': mock_lyrics
        }
    })

@app.route('/recommend/songs', methods=['GET'])
def recommend_songs():
    """获取推荐歌曲"""
    songs_param = request.args.get('songs', '')
    limit = int(request.args.get('limit', 10))
    
    # 简单推荐 - 返回随机的歌曲
    import random
    recommendations = random.sample(MOCK_SONGS, min(limit, len(MOCK_SONGS)))
    
    logging.info(f"生成推荐 -> {len(recommendations)} 首歌曲")
    
    return jsonify({
        'data': recommendations
    })

@app.route('/playlist/detail', methods=['GET'])
def playlist_detail():
    """获取播放列表详情"""
    playlist_id = request.args.get('id', type=int)
    
    logging.info(f"获取播放列表 {playlist_id}")
    
    return jsonify({
        'playlist': {
            'id': playlist_id,
            'name': f'Playlist {playlist_id}',
            'trackCount': len(MOCK_SONGS),
            'tracks': MOCK_SONGS
        }
    })

@app.route('/artist', methods=['GET'])
def artist_info():
    """获取艺术家信息"""
    artist_id = request.args.get('id', type=int)
    
    return jsonify({
        'artist': {
            'id': artist_id,
            'name': f'Artist {artist_id}',
            'picUrl': 'https://p1.music.126.net/xxx.jpg'
        }
    })

@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'service': 'Netease Cloud Music API Mock'
    }), 200

@app.route('/', methods=['GET'])
def index():
    """服务信息"""
    return jsonify({
        'name': '网易云音乐 API 本地模拟服务',
        'version': '1.0.0',
        'description': '用于 Claudio AI DJ 系统的网易云音乐 API 模拟服务',
        'endpoints': {
            '/search': '搜索歌曲 (GET)',
            '/song/url': '获取歌曲直链 (GET)',
            '/lyric': '获取歌词 (GET)',
            '/recommend/songs': '获取推荐 (GET)',
            '/playlist/detail': '获取播放列表 (GET)',
            '/artist': '获取艺术家信息 (GET)',
            '/health': '健康检查 (GET)'
        }
    })

if __name__ == '__main__':
    print("🎵 网易云音乐 API 模拟服务启动在 http://localhost:3000")
    print("📖 访问 http://localhost:3000 查看可用端点")
    app.run(host='0.0.0.0', port=3000, debug=True)
