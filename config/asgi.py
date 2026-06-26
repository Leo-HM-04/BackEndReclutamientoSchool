import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from apps.interviews.routing import websocket_urlpatterns

django_asgi_app = get_asgi_application()

# Daphne pasa FORCE_SCRIPT_NAME como root_path en cada scope ASGI.
# URLRouter valida que el path empiece con root_path, lo que rompe las
# conexiones WebSocket que llegan directo (navegador → Django) sin el prefijo.
# Eliminamos root_path del scope para que URLRouter haga match con el path puro.
_ws_router = URLRouter(websocket_urlpatterns)


async def _websocket_app(scope, receive, send):
    scope = {**scope, 'root_path': ''}
    return await _ws_router(scope, receive, send)


application = ProtocolTypeRouter({
    'http': django_asgi_app,
    'websocket': _websocket_app,
})
