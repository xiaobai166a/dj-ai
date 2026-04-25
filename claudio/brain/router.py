import re
import json
from enum import Enum

class IntentType(Enum):
    CHAT = "chat"
    MUSIC_SEARCH = "music_search"
    MUSIC_PLAY = "music_play"
    SCHEDULE = "schedule"
    WEATHER = "weather"
    CALENDAR = "calendar"
    OTHER = "other"

class Router:
    """意图分流器"""
    
    MUSIC_KEYWORDS = ['播放', '放', '搜索', '推荐', '歌', '音乐', '歌词', '下一首', '上一首', '暂停', '继续']
    SCHEDULE_KEYWORDS = ['日程', '安排', '计划', '明天', '今天', '提醒', '约']
    WEATHER_KEYWORDS = ['天气', '温度', '下雨', '阴天', '晴天']
    
    @staticmethod
    def route(user_input: str, metadata: dict = None) -> dict:
        """
        分流用户输入
        返回：{
            'intent': IntentType,
            'data': 提取的关键数据,
            'confidence': 置信度,
            'should_use_claude': 是否应调用Claude
        }
        """
        metadata = metadata or {}
        
        # 对关键词的简单检测
        input_lower = user_input.lower()
        
        # 检查各类型意图
        if any(kw in input_lower for kw in Router.MUSIC_KEYWORDS):
            if any(word in input_lower for word in ['搜索', '推荐', '找']):
                return {
                    'intent': IntentType.MUSIC_SEARCH,
                    'data': {'query': user_input},
                    'confidence': 0.8,
                    'should_use_claude': False
                }
            else:
                return {
                    'intent': IntentType.MUSIC_PLAY,
                    'data': {'command': user_input},
                    'confidence': 0.75,
                    'should_use_claude': False
                }
        
        if any(kw in input_lower for kw in Router.SCHEDULE_KEYWORDS):
            return {
                'intent': IntentType.SCHEDULE,
                'data': {'query': user_input},
                'confidence': 0.7,
                'should_use_claude': True
            }
        
        if any(kw in input_lower for kw in Router.WEATHER_KEYWORDS):
            return {
                'intent': IntentType.WEATHER,
                'data': {'query': user_input},
                'confidence': 0.7,
                'should_use_claude': False
            }
        
        # 默认走Claude处理
        return {
            'intent': IntentType.CHAT,
            'data': {'input': user_input},
            'confidence': 0.5,
            'should_use_claude': True
        }
