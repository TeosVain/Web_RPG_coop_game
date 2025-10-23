from django.urls import path
from ws import consumers

websocket_urlpatterns = [
    path("ws/session/<int:session_id>/", consumers.GameSessionConsumer.as_asgi()),
    path("ws/lobby/<int:lobby_id>/", consumers.LobbyConsumer.as_asgi()),
]