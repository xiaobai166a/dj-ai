from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChatViewSet, PlayHistoryViewSet, MusicViewSet, MoodViewSet, SchedulerViewSet

router = DefaultRouter()
router.register(r'chat', ChatViewSet, basename='chat')
router.register(r'plays', PlayHistoryViewSet, basename='plays')
router.register(r'music', MusicViewSet, basename='music')
router.register(r'moods', MoodViewSet, basename='moods')
router.register(r'scheduler', SchedulerViewSet, basename='scheduler')

urlpatterns = [
    path('', include(router.urls)),
]
