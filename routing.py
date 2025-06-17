from django.urls import re_path
from handbooks.consumers import BattleConsumer

websocket_urlpatterns = [
    re_path(r'ws/battle/$', BattleConsumer.as_asgi()),
]