import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from claudio.core.models import ChatMessage, PlayHistory, DJState
from claudio.brain.router import Router
from claudio.brain.context import ContextAssembler
from claudio.brain.claude import ClaudeAdapter
from claudio.integrations.clients import NetEaseCloudMusicClient
from django.conf import settings

logger = logging.getLogger(__name__)

class ChatConsumer(AsyncWebsocketConsumer):
    """聊天 WebSocket 消费者"""
    
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'chat_{self.user_id}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        
        # 欢迎消息
        await self.send(json.dumps({
            'type': 'connection',
            'message': f'欢迎使用 Claudio DJ！'
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            user_message = data.get('message', '')
            environment = data.get('environment', {})
            
            # 1. 保存用户消息
            await self._save_message(self.user_id, 'user', user_message)
            
            # 2. 意图分流
            route_result = Router.route(user_message, environment)
            
            # 3. 组装上下文
            system_prompt = await self._get_system_prompt(self.user_id)
            context = ContextAssembler.assemble_context(self.user_id, user_message, environment)
            
            # 4. 调用Claude
            if route_result['should_use_claude']:
                claude_adapter = ClaudeAdapter(settings.CLAUDE_API_KEY)
                response = claude_adapter.process(context, user_message)
            else:
                # 简单响应
                response = {
                    'say': f'我找到了关于"{user_message}"的信息',
                    'play': [],
                    'reason': 'Direct routing',
                    'segue': ''
                }
            
            # 5. 保存AI消息
            await self._save_message(
                self.user_id,
                'assistant',
                response['say'],
                response.get('reason', '')
            )
            
            # 6. 发送响应
            await self.send(json.dumps({
                'type': 'response',
                'say': response['say'],
                'play': response['play'],
                'reasoning': response.get('reason', ''),
                'segue': response.get('segue', ''),
                'route_intent': route_result['intent'].value if hasattr(route_result['intent'], 'value') else str(route_result['intent'])
            }))
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            await self.send(json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    @sync_to_async
    def _save_message(self, user_id: str, role: str, content: str, reasoning: str = ''):
        ChatMessage.objects.create(
            user_id=user_id,
            role=role,
            content=content,
            reasoning=reasoning
        )
    
    @sync_to_async
    def _get_system_prompt(self, user_id: str) -> str:
        try:
            dj_state = DJState.objects.get(user_id=user_id)
            return dj_state.system_prompt
        except:
            return ContextAssembler._get_dj_persona()

class PlayerConsumer(AsyncWebsocketConsumer):
    """播放器 WebSocket 消费者"""
    
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'player_{self.user_id}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            action = data.get('action')
            
            if action == 'search':
                query = data.get('query', '')
                ncm_client = NetEaseCloudMusicClient()
                results = ncm_client.search_songs(query, limit=10)
                
                await self.send(json.dumps({
                    'type': 'search_results',
                    'results': results
                }))
            
            elif action == 'play':
                song_id = data.get('song_id')
                ncm_client = NetEaseCloudMusicClient()
                url = ncm_client.get_song_url(song_id)
                
                await self.send(json.dumps({
                    'type': 'now_playing',
                    'song_id': song_id,
                    'url': url
                }))
            
        except Exception as e:
            logger.error(f"Player error: {e}")
            await self.send(json.dumps({
                'type': 'error',
                'message': str(e)
            }))
