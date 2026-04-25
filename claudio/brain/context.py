import json
from typing import List, Dict, Any
from pathlib import Path
from claudio.core.models import ChatMessage, PlayHistory, UserProfile, MoodRecord, DJState

class ContextAssembler:
    """提示词组装器"""
    
    @staticmethod
    def assemble_context(user_id: str, user_input: str, environment: dict = None) -> str:
        """
        组装上下文，返回完整的system prompt + user prompt
        按照架构的6层组装：
        1. 系统提示词
        2. 用户语料
        3. 环境注入
        4. 已检索记忆
        5. 用户输入
        6. 执行轨迹
        """
        environment = environment or {}
        fragments = []
        
        # 1. 系统提示词
        dj_persona = ContextAssembler._get_dj_persona()
        fragments.append(f"### DJ 人设\n{dj_persona}")
        
        # 2. 用户语料
        user_taste = ContextAssembler._get_user_taste(user_id)
        if user_taste:
            fragments.append(f"### 用户品味\n{user_taste}")
        
        # 3. 环境注入
        env_context = ContextAssembler._build_environment_context(environment)
        if env_context:
            fragments.append(f"### 当前环境\n{env_context}")
        
        # 4. 已检索记忆
        memory = ContextAssembler._get_recent_memory(user_id)
        if memory:
            fragments.append(f"### 最近记忆\n{memory}")
        
        # 5. 用户输入
        fragments.append(f"### 用户输入\n{user_input}")
        
        # 6. 执行轨迹
        execution_trace = ContextAssembler._get_execution_trace(user_id)
        if execution_trace:
            fragments.append(f"### 执行轨迹\n{execution_trace}")
        
        return "\n\n".join(fragments)
    
    @staticmethod
    def _get_dj_persona() -> str:
        """从prompts文件读取DJ人设"""
        prompt_file = Path(__file__).parent.parent / 'prompts' / 'dj-persona.md'
        if prompt_file.exists():
            return prompt_file.read_text(encoding='utf-8')
        return "你是Claudio，一位热情的DJ。你了解用户的音乐品味，能给出个性化推荐。"
    
    @staticmethod
    def _get_user_taste(user_id: str) -> str:
        """获取用户品味语料"""
        taste_file = Path('/workspaces/dj-ai/user_context') / f'{user_id}_taste.md'
        try:
            if taste_file.exists():
                return taste_file.read_text(encoding='utf-8')
        except Exception:
            pass
        return ""
    
    @staticmethod
    def _build_environment_context(environment: dict) -> str:
        """构建环境上下文"""
        parts = []
        if environment.get('weather'):
            parts.append(f"天气: {environment['weather']}")
        if environment.get('temperature'):
            parts.append(f"温度: {environment['temperature']}")
        if environment.get('time_of_day'):
            parts.append(f"时间: {environment['time_of_day']}")
        if environment.get('calendar_events'):
            parts.append(f"日程: {', '.join(environment['calendar_events'])}")
        return "\n".join(parts)
    
    @staticmethod
    def _get_recent_memory(user_id: str) -> str:
        """获取最近N条消息和播放历史"""
        messages = ChatMessage.objects.filter(user_id=user_id).order_by('-created_at')[:5]
        plays = PlayHistory.objects.filter(user_id=user_id).order_by('-played_at')[:3]
        moods = MoodRecord.objects.filter(user_id=user_id).order_by('-recorded_at')[:3]
        
        parts = []
        if messages:
            parts.append("最近交互:")
            for msg in reversed(messages):
                parts.append(f"- {msg.role}: {msg.content[:100]}")
        
        if plays:
            parts.append("\n最近播放:")
            for play in plays:
                parts.append(f"- {play.song_name} - {play.artist}")
        
        if moods:
            parts.append("\n最近心情:")
            for mood in moods:
                parts.append(f"- {mood.recorded_at.strftime('%H:%M')}: {mood.mood}")
        
        return "\n".join(parts)
    
    @staticmethod
    def _get_execution_trace(user_id: str) -> str:
        """获取最近的执行轨迹"""
        dj_state = DJState.objects.filter(user_id=user_id).first()
        if not dj_state:
            return ""
        
        trace = []
        if dj_state.current_playlist:
            trace.append(f"当前播放队列: {len(dj_state.current_playlist)} 首歌")
            if dj_state.current_queue_index < len(dj_state.current_playlist):
                current = dj_state.current_playlist[dj_state.current_queue_index]
                trace.append(f"正在播放: {current.get('name', '...')}")
        
        return "\n".join(trace)
