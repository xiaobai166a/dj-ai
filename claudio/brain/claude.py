import json
import subprocess
from typing import Dict, Any, List
from anthropic import Anthropic
import logging

logger = logging.getLogger(__name__)

class ClaudeAdapter:
    """Claude API 适配器"""
    
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"
    
    def process(self, system_prompt: str, user_message: str, conversation_history: List = None) -> Dict[str, Any]:
        """
        处理用户消息，使用Claude
        返回: {
            'say': 要说出的文本,
            'play': [{song_id, name, artist}, ...],
            'reason': 推理过程,
            'segue': 过渡语,
            'actions': [...]
        }
        """
        conversation_history = conversation_history or []
        
        # 构建消息
        messages = conversation_history + [
            {"role": "user", "content": user_message}
        ]
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system_prompt,
                messages=messages
            )
            
            response_text = response.content[0].text
            
            # 解析响应
            result = self._parse_response(response_text)
            return result
            
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return {
                'say': '抱歉，我现在暂时无法响应。',
                'play': [],
                'reason': str(e),
                'segue': '',
                'actions': []
            }
    
    @staticmethod
    def _parse_response(response_text: str) -> Dict[str, Any]:
        """
        解析Claude的响应
        期望格式：
        SAY: ...
        PLAY: [...]
        REASON: ...
        SEGUE: ...
        ACTIONS: [...]
        """
        result = {
            'say': '',
            'play': [],
            'reason': '',
            'segue': '',
            'actions': [],
            'raw_response': response_text
        }
        
        lines = response_text.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if line.startswith('SAY:'):
                if current_section:
                    result[current_section.lower()] = '\n'.join(current_content).strip()
                current_section = 'SAY'
                current_content = [line[4:].strip()]
            elif line.startswith('PLAY:'):
                if current_section:
                    result[current_section.lower()] = '\n'.join(current_content).strip()
                current_section = 'PLAY'
                current_content = [line[5:].strip()]
            elif line.startswith('REASON:'):
                if current_section:
                    result[current_section.lower()] = '\n'.join(current_content).strip()
                current_section = 'REASON'
                current_content = [line[7:].strip()]
            elif line.startswith('SEGUE:'):
                if current_section:
                    result[current_section.lower()] = '\n'.join(current_content).strip()
                current_section = 'SEGUE'
                current_content = [line[6:].strip()]
            elif line.startswith('ACTIONS:'):
                if current_section:
                    result[current_section.lower()] = '\n'.join(current_content).strip()
                current_section = 'ACTIONS'
                current_content = [line[8:].strip()]
            else:
                if current_section:
                    current_content.append(line)
        
        if current_section:
            result[current_section.lower()] = '\n'.join(current_content).strip()
        
        # 尝试解析PLAY列表
        try:
            play_str = result.get('play', '')
            if play_str:
                result['play'] = json.loads(play_str)
        except:
            result['play'] = []
        
        return result
