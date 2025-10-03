import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup() # Инициализация Django до всех каскадных импортов ОЧЕНЬ ВАЖНО!!!

import config.routing
from config.middleware import JWTAuthMiddleware


application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": JWTAuthMiddleware(
        URLRouter(
            config.routing.websocket_urlpatterns
        )
    ),
})