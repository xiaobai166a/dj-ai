import requests
import logging
from typing import List, Dict, Optional
from django.conf import settings

logger = logging.getLogger(__name__)

class NetEaseCloudMusicClient:
    """网易云音乐API客户端"""
    
    def __init__(self):
        self.base_url = settings.NETEASE_API_URL
    
    def search_songs(self, query: str, limit: int = 20) -> List[Dict]:
        """搜索歌曲"""
        try:
            response = requests.get(
                f"{self.base_url}/search",
                params={'keywords': query, 'limit': limit},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('result', {}).get('songs', [])
            return []
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def get_song_url(self, song_id: int) -> Optional[str]:
        """获取歌曲直链"""
        try:
            response = requests.get(
                f"{self.base_url}/song/url",
                params={'id': song_id},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                urls = data.get('data', [])
                if urls:
                    return urls[0].get('url')
            return None
        except Exception as e:
            logger.error(f"Get URL error: {e}")
            return None
    
    def get_lyric(self, song_id: int) -> Optional[str]:
        """获取歌词"""
        try:
            response = requests.get(
                f"{self.base_url}/lyric",
                params={'id': song_id},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('lrc', {}).get('lyric')
            return None
        except Exception as e:
            logger.error(f"Get lyric error: {e}")
            return None
    
    def get_recommendations(self, song_ids: List[int] = None, limit: int = 10) -> List[Dict]:
        """获取推荐歌曲"""
        try:
            params = {'limit': limit}
            if song_ids:
                params['songs'] = ','.join(map(str, song_ids[:5]))
            
            response = requests.get(
                f"{self.base_url}/recommend/songs",
                params=params,
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            return []
        except Exception as e:
            logger.error(f"Recommendation error: {e}")
            return []

class FishTTSClient:
    """Fish Audio TTS客户端"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.FISH_TTS_KEY
        self.base_url = "https://api.fish.audio/v1"
    
    def synthesize(self, text: str, voice_id: str = 'default') -> Optional[bytes]:
        """合成语音"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            response = requests.post(
                f"{self.base_url}/tts",
                json={
                    'text': text,
                    'voice_id': voice_id,
                },
                headers=headers,
                timeout=30
            )
            if response.status_code == 200:
                return response.content
            logger.error(f"TTS error: {response.status_code}")
            return None
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return None

class WeatherClient:
    """天气API客户端"""
    
    def __init__(self):
        self.api_key = settings.WEATHER_API_KEY
    
    def get_weather(self, city: str) -> Optional[Dict]:
        """获取天气信息"""
        try:
            response = requests.get(
                "https://api.weatherapi.com/v1/current.json",
                params={'key': self.api_key, 'q': city},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Weather error: {e}")
            return None

class FeishuClient:
    """飞书API客户端"""
    
    def __init__(self):
        self.app_id = settings.FEISHU_APP_ID
        self.app_secret = settings.FEISHU_APP_SECRET
        self.base_url = "https://open.feishu.cn/open-apis"
        self.access_token = None
    
    def _get_access_token(self) -> Optional[str]:
        """获取访问令牌"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/v3/tenant_access_token/internal",
                json={'app_id': self.app_id, 'app_secret': self.app_secret},
                timeout=10
            )
            if response.status_code == 200:
                self.access_token = response.json().get('tenant_access_token')
                return self.access_token
            return None
        except Exception as e:
            logger.error(f"Feishu auth error: {e}")
            return None
    
    def get_calendar_events(self, user_id: str) -> List[Dict]:
        """获取日历事件"""
        if not self.access_token:
            self._get_access_token()
        
        if not self.access_token:
            return []
        
        try:
            headers = {'Authorization': f'Bearer {self.access_token}'}
            response = requests.get(
                f"{self.base_url}/calendar/v4/calendars/primary/events",
                headers=headers,
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get('data', {}).get('items', [])
            return []
        except Exception as e:
            logger.error(f"Feishu calendar error: {e}")
            return []

class UPnPClient:
    """UPnP音感管理客户端"""
    
    def __init__(self, device_ip: str = None):
        self.device_ip = device_ip or '192.168.1.100'
    
    def set_volume(self, volume: int):
        """设置音量 0-100"""
        try:
            volume = max(0, min(100, volume))
            requests.post(
                f"http://{self.device_ip}:8008/setVolume",
                json={'volume': volume},
                timeout=5
            )
        except Exception as e:
            logger.error(f"UPnP error: {e}")
    
    def play(self):
        """播放"""
        try:
            requests.post(
                f"http://{self.device_ip}:8008/play",
                timeout=5
            )
        except Exception as e:
            logger.error(f"UPnP play error: {e}")
    
    def pause(self):
        """暂停"""
        try:
            requests.post(
                f"http://{self.device_ip}:8008/pause",
                timeout=5
            )
        except Exception as e:
            logger.error(f"UPnP pause error: {e}")
