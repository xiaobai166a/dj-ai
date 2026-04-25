from django.contrib import admin
from .models import UserProfile, ChatMessage, PlayHistory, MoodRecord, DJState, ScheduledTask, TTSCache

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'created_at', 'updated_at')
    search_fields = ('user_id',)

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'role', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user_id', 'content')

@admin.register(PlayHistory)
class PlayHistoryAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'song_name', 'artist', 'played_at', 'completion')
    list_filter = ('played_at',)
    search_fields = ('user_id', 'song_name', 'artist')

@admin.register(MoodRecord)
class MoodRecordAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'mood', 'confidence', 'recorded_at')
    list_filter = ('mood', 'recorded_at')
    search_fields = ('user_id',)

@admin.register(DJState)
class DJStateAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'last_interaction_at', 'created_at')
    search_fields = ('user_id',)

@admin.register(ScheduledTask)
class ScheduledTaskAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'task_type', 'scheduled_at', 'status')
    list_filter = ('task_type', 'status', 'scheduled_at')
    search_fields = ('user_id',)

@admin.register(TTSCache)
class TTSCacheAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'text_hash', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user_id', 'text_hash')
