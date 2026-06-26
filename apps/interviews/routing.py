"""WebSocket routing para el bot de entrevistas."""
from django.urls import re_path
from .consumers import InterviewBotConsumer

websocket_urlpatterns = [
    re_path(r'^/?ws/entrevista/(?P<token>[0-9a-f-]+)/$', InterviewBotConsumer.as_asgi()),
]
