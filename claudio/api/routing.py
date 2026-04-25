from django.urls import path, re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<user_id>\w+)/$', consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/player/(?P<user_id>\w+)/$', consumers.PlayerConsumer.as_asgi()),
]
