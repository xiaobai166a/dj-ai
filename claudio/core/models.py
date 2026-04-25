from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone

class UserProfile(models.Model):
    """用户品味语料存储"""
    user_id = models.CharField(max_length=255, unique=True, primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = '用户档案'
        verbose_name_plural = '用户档案'

class ChatMessage(models.Model):
    """聊天消息记录"""
    user_id = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=[('user', '用户'), ('assistant', 'AI')])
    content = models.TextField()
    reasoning = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [models.Index(fields=['user_id', '-created_at'])]
        verbose_name = '聊天消息'
        verbose_name_plural = '聊天消息'

class PlayHistory(models.Model):
    """播放历史"""
    user_id = models.CharField(max_length=255)
    song_id = models.CharField(max_length=255)
    song_name = models.CharField(max_length=500)
    artist = models.CharField(max_length=500)
    album = models.CharField(max_length=500)
    duration = models.IntegerField()
    played_at = models.DateTimeField(auto_now_add=True)
    completion = models.FloatField(default=0.0)  # 完成度 0-1
    
    class Meta:
        indexes = [models.Index(fields=['user_id', '-played_at'])]
        verbose_name = '播放历史'
        verbose_name_plural = '播放历史'

class MoodRecord(models.Model):
    """心情记录"""
    user_id = models.CharField(max_length=255)
    mood = models.CharField(max_length=50)
    confidence = models.FloatField()  # 0-1
    context = models.TextField(blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [models.Index(fields=['user_id', '-recorded_at'])]
        verbose_name = '心情记录'
        verbose_name_plural = '心情记录'

class DJState(models.Model):
    """DJ状态和上下文"""
    user_id = models.CharField(max_length=255, unique=True)
    current_playlist = models.JSONField(default=list)
    current_queue_index = models.IntegerField(default=0)
    system_prompt = models.TextField(blank=True)
    environment_state = models.JSONField(default=dict)  # 天气、日历等
    last_interaction_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'DJ状态'
        verbose_name_plural = 'DJ状态'

class ScheduledTask(models.Model):
    """定时任务"""
    TASK_TYPES = [
        ('planning', '规划'),
        ('morning_brief', '早间简报'),
        ('mood_check', '心情检查'),
        ('routine', '日常例程'),
    ]
    
    user_id = models.CharField(max_length=255)
    task_type = models.CharField(max_length=50, choices=TASK_TYPES)
    scheduled_at = models.DateTimeField()
    executed_at = models.DateTimeField(blank=True, null=True)
    result = models.JSONField(default=dict)
    status = models.CharField(max_length=20, default='pending')
    
    class Meta:
        indexes = [models.Index(fields=['user_id', 'scheduled_at'])]
        verbose_name = '定时任务'
        verbose_name_plural = '定时任务'

class TTSCache(models.Model):
    """TTS缓存"""
    user_id = models.CharField(max_length=255)
    text_hash = models.CharField(max_length=64)
    text_content = models.TextField()
    audio_file = models.FileField(upload_to='tts/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [models.Index(fields=['user_id', 'text_hash'])]
        verbose_name = 'TTS缓存'
        verbose_name_plural = 'TTS缓存'
