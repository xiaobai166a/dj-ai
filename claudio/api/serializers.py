from rest_framework import serializers
from claudio.core.models import ChatMessage, PlayHistory, MoodRecord, DJState

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'user_id', 'role', 'content', 'reasoning', 'created_at']
        read_only_fields = ['id', 'created_at']

class PlayHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayHistory
        fields = ['id', 'user_id', 'song_id', 'song_name', 'artist', 'album', 'duration', 'played_at', 'completion']
        read_only_fields = ['id', 'played_at']

class MoodRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodRecord
        fields = ['id', 'user_id', 'mood', 'confidence', 'context', 'recorded_at']
        read_only_fields = ['id', 'recorded_at']

class DJStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DJState
        fields = ['user_id', 'current_playlist', 'current_queue_index', 'system_prompt', 'environment_state', 'last_interaction_at', 'created_at']
        read_only_fields = ['last_interaction_at', 'created_at']

class ChatRequestSerializer(serializers.Serializer):
    """聊天请求"""
    user_id = serializers.CharField(max_length=255)
    message = serializers.CharField(max_length=2000)
    environment = serializers.JSONField(required=False, default=dict)

class MusicSearchSerializer(serializers.Serializer):
    """音乐搜索请求"""
    query = serializers.CharField(max_length=500)
    limit = serializers.IntegerField(default=20, min_value=1, max_value=50)

class PlaylistSerializer(serializers.Serializer):
    """播放列表"""
    songs = serializers.ListField(child=serializers.JSONField())
    current_index = serializers.IntegerField(default=0)
