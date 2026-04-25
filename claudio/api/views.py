from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Q
import logging

from claudio.core.models import ChatMessage, PlayHistory, MoodRecord, DJState
from .serializers import (
    ChatMessageSerializer, PlayHistorySerializer, MoodRecordSerializer,
    DJStateSerializer, ChatRequestSerializer, MusicSearchSerializer
)
from claudio.brain.router import Router
from claudio.brain.context import ContextAssembler
from claudio.brain.claude import ClaudeAdapter
from claudio.brain.scheduler import Scheduler, MoodAnalyzer
from claudio.integrations.clients import (
    NetEaseCloudMusicClient, FishTTSClient, WeatherClient, FeishuClient
)
from django.conf import settings

logger = logging.getLogger(__name__)

class ChatViewSet(viewsets.ModelViewSet):
    """聊天API"""
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    parser_classes = (MultiPartParser, FormParser)
    
    @action(detail=False, methods=['post'])
    def send_message(self, request):
        """处理聊天消息"""
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        user_id = serializer.validated_data['user_id']
        message = serializer.validated_data['message']
        environment = serializer.validated_data.get('environment', {})
        
        try:
            # 1. 保存用户消息
            ChatMessage.objects.create(
                user_id=user_id,
                role='user',
                content=message
            )
            
            # 2. 意图分流
            route_result = Router.route(message, environment)
            
            # 3. 组装上下文
            system_prompt = self._get_system_prompt(user_id)
            context = ContextAssembler.assemble_context(user_id, message, environment)
            
            # 4. 调用Claude
            if route_result['should_use_claude']:
                claude_adapter = ClaudeAdapter(settings.CLAUDE_API_KEY)
                conversation = self._get_conversation_history(user_id)
                response = claude_adapter.process(context, message, conversation)
            else:
                response = {
                    'say': f'已为您查询{message}',
                    'play': [],
                    'reason': 'Direct routing'
                }
            
            # 5. 保存AI回复
            ChatMessage.objects.create(
                user_id=user_id,
                role='assistant',
                content=response['say'],
                reasoning=response.get('reason', '')
            )
            
            # 6. 分析用户心情
            mood_analysis = MoodAnalyzer.analyze_mood(message)
            if mood_analysis['confidence'] > 0.5:
                MoodRecord.objects.create(
                    user_id=user_id,
                    mood=mood_analysis['mood'],
                    confidence=mood_analysis['confidence'],
                    context=message
                )
            
            return Response({
                'say': response['say'],
                'play': response.get('play', []),
                'reasoning': response.get('reason', ''),
                'segue': response.get('segue', ''),
                'intent': route_result['intent'].value if hasattr(route_result['intent'], 'value') else str(route_result['intent'])
            })
        
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """获取聊天历史"""
        user_id = request.query_params.get('user_id')
        limit = int(request.query_params.get('limit', 20))
        
        messages = ChatMessage.objects.filter(
            user_id=user_id
        ).order_by('-created_at')[:limit]
        
        serializer = self.get_serializer(reversed(messages), many=True)
        return Response(serializer.data)
    
    def _get_system_prompt(self, user_id: str) -> str:
        try:
            dj_state = DJState.objects.get(user_id=user_id)
            return dj_state.system_prompt
        except:
            return ContextAssembler._get_dj_persona()
    
    def _get_conversation_history(self, user_id: str, limit: int = 10):
        messages = ChatMessage.objects.filter(
            user_id=user_id
        ).order_by('-created_at')[:limit]
        
        history = []
        for msg in reversed(messages):
            history.append({
                'role': msg.role,
                'content': msg.content
            })
        return history

class PlayHistoryViewSet(viewsets.ModelViewSet):
    """播放历史API"""
    queryset = PlayHistory.objects.all()
    serializer_class = PlayHistorySerializer
    
    @action(detail=False, methods=['post'])
    def record_play(self, request):
        """记录播放"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """获取最近播放"""
        user_id = request.query_params.get('user_id')
        limit = int(request.query_params.get('limit', 10))
        
        plays = PlayHistory.objects.filter(
            user_id=user_id
        ).order_by('-played_at')[:limit]
        
        serializer = self.get_serializer(plays, many=True)
        return Response(serializer.data)

class MusicViewSet(viewsets.ViewSet):
    """音乐API"""
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """搜索音乐"""
        serializer = MusicSearchSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        query = serializer.validated_data['query']
        limit = serializer.validated_data.get('limit', 20)
        
        ncm_client = NetEaseCloudMusicClient()
        results = ncm_client.search_songs(query, limit=limit)
        
        return Response({'results': results})
    
    @action(detail=False, methods=['get'])
    def recommend(self, request):
        """获取推荐"""
        user_id = request.query_params.get('user_id')
        limit = int(request.query_params.get('limit', 10))
        
        # 获取用户最近播放的歌曲
        recent_plays = PlayHistory.objects.filter(
            user_id=user_id
        ).order_by('-played_at')[:5].values_list('song_id', flat=True)
        
        ncm_client = NetEaseCloudMusicClient()
        recommendations = ncm_client.get_recommendations(list(recent_plays), limit=limit)
        
        return Response({'recommendations': recommendations})

class MoodViewSet(viewsets.ModelViewSet):
    """心情API"""
    queryset = MoodRecord.objects.all()
    serializer_class = MoodRecordSerializer
    
    @action(detail=False, methods=['post'])
    def report_mood(self, request):
        """上报心情"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def mood_trend(self, request):
        """心情趋势"""
        user_id = request.query_params.get('user_id')
        limit = int(request.query_params.get('limit', 30))
        
        moods = MoodRecord.objects.filter(
            user_id=user_id
        ).order_by('-recorded_at')[:limit]
        
        serializer = self.get_serializer(moods, many=True)
        return Response(serializer.data)

class SchedulerViewSet(viewsets.ViewSet):
    """调度API"""
    
    @action(detail=False, methods=['post'])
    def schedule_daily(self, request):
        """安排每日任务"""
        user_id = request.data.get('user_id')
        Scheduler.schedule_daily_tasks(user_id)
        return Response({'status': 'scheduled'})
    
    @action(detail=False, methods=['get'])
    def pending_tasks(self, request):
        """获取待执行任务"""
        user_id = request.query_params.get('user_id')
        tasks = Scheduler.get_pending_tasks(user_id)
        
        return Response({
            'tasks': [{
                'id': t.id,
                'type': t.task_type,
                'scheduled_at': t.scheduled_at
            } for t in tasks]
        })
    
    @action(detail=False, methods=['post'])
    def execute_task(self, request):
        """执行任务"""
        task_id = request.data.get('task_id')
        from claudio.core.models import ScheduledTask
        try:
            task = ScheduledTask.objects.get(id=task_id)
            result = Scheduler.execute_task(task)
            return Response(result)
        except ScheduledTask.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)
