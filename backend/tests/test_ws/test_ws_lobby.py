import jwt
import pytest
import time
from django.conf import settings
from channels.testing import WebsocketCommunicator

from channels.db import database_sync_to_async
from config.asgi import application
from config.middleware import JWTAuthMiddlewareStack
from scenario.models import Lobby
from tests.test_ws.mocks import MockConsumer


class TestLobbyWebSocketConnections:
    """Тесты WebSocket подключений к лобби"""

    @pytest.mark.asyncio
    async def test_ws_connect_with_jwt(self, test_user, lobby_with_slots):
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator.connect()
        assert connected
        response = await communicator.receive_json_from()
        assert response["type"] == "lobby_event"
        message = response["message"]
        assert message["action"] == "join_lobby"
        assert message['data']['player_username'] == test_user.username
        assert message['data']['slot_number'] is not None
        assert message['data']['hero_name'] is None
        assert message['data']['ready'] is False
        await communicator.disconnect()

    @pytest.mark.asyncio
    async def test_ws_connect_without_jwt(self, lobby_with_slots):
        path = f"/ws/lobby/{lobby_with_slots.id}/"
        communicator = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator.connect()
        assert connected
        response = await communicator.receive_json_from(timeout=1)
        assert response["type"] == "lobby_event"
        assert response["event_type"] == "error"
        message = response["message"]
        assert message["code"] == "not_authenticated"
        close_response = await communicator.receive_output(timeout=1)
        assert close_response["type"] == "websocket.close"

    @pytest.mark.asyncio
    async def test_ws_connect_to_nonexistent_lobby(self, test_user):
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/9999/?token={token}"
        communicator = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator.connect()
        assert connected
        response = await communicator.receive_json_from(timeout=1)
        assert response["type"] == "lobby_event"
        assert response["event_type"] == "error"
        message = response["message"]
        assert message["code"] == "lobby_not_found"
        close_response = await communicator.receive_output(timeout=1)
        assert close_response["type"] == "websocket.close"

    @pytest.mark.asyncio
    async def test_existing_user_receives_notification_when_new_user_joins(self, lobby_with_slots, create_host_connection, test_user):
        communicator_host = create_host_connection
        connected, _ = await communicator_host.connect()
        assert connected
        response_selfconnect = await communicator_host.receive_json_from(timeout=1)
        assert response_selfconnect['message']['data']['player_username'] == "hostuser"
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator_user.connect()
        assert connected
        response_host = await communicator_host.receive_json_from(timeout=1)
        assert response_host["type"] == "lobby_event"
        message = response_host["message"]
        assert message["action"] == "join_lobby"
        assert message['data']['player_username'] == test_user.username
        assert message['data']['slot_number'] is not None
        assert message['data']['hero_name'] is None
        assert message['data']['ready'] is False
        await communicator_host.disconnect()
        await communicator_user.disconnect()

    @pytest.mark.asyncio
    async def test_user_get_info_about_lobby_slots_on_join(self, lobby_with_slots, create_host_connection, test_user):
        communicator_host = create_host_connection
        await communicator_host.connect()
        time.sleep(0.1)
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator_user.connect()
        assert connected
        response_user = await communicator_user.receive_json_from(timeout=1)
        assert response_user["type"] == "lobby_event"
        message = response_user["message"]
        assert message["action"] == "join_lobby"
        assert "all_reserved_slots" in message["data"]
        reserved_slots = message["data"]["all_reserved_slots"]
        assert isinstance(reserved_slots, list)
        assert reserved_slots[0]["player_username"] == "hostuser"
        assert reserved_slots[0]["slot_number"] == 1
        assert reserved_slots[1]["player_username"] == test_user.username
        assert reserved_slots[1]["slot_number"] == 2
        await communicator_host.disconnect()
        await communicator_user.disconnect()


    @pytest.mark.asyncio
    async def test_connect_with_invalid_jwt_fails(self, lobby_with_slots):
        token = 'invalidtoken'
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        connected, _ = await communicator.connect()
        assert connected
        response = await communicator.receive_json_from(timeout=1)
        assert response["type"] == "lobby_event"
        assert response["event_type"] == "error"
        message = response["message"]
        assert message["code"] == "not_authenticated"
        close_response = await communicator.receive_output(timeout=1)
        assert close_response["type"] == "websocket.close"

    @pytest.mark.asyncio
    async def test_reconect_same_user(self, lobby_with_slots, test_user, create_host_connection):
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        await communicator_user.connect()
        response = await communicator_user.receive_json_from(timeout=1)
        assert response['message']['data']['slot_number'] == 1
        await communicator_user.disconnect()
        time.sleep(0.1)
        communicator_host = create_host_connection
        await communicator_host.connect()
        time.sleep(0.1)
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user_2 = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        await communicator_user_2.connect()
        response = await communicator_user_2.receive_json_from(timeout=1)
        assert response['message']['data']['slot_number'] == 2
        await communicator_user_2.disconnect()
        await communicator_host.disconnect()


class TestLobbyWSLeave:
    """Тесты отключения от WebSocket лобби"""

    @pytest.mark.asyncio
    async def test_host_leaves_lobby_and_lobby_closed(self, lobby_with_slots, test_host_user):
        token = jwt.encode(
            {"user_id": test_host_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_host = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        await communicator_host.connect()
        response = await communicator_host.receive_json_from(timeout=1)
        assert response['message']['data']['slot_number'] == 1
        lobby = await database_sync_to_async(
            lambda: Lobby.objects.filter(id=lobby_with_slots.id).first()
        )()
        assert lobby.id is lobby_with_slots.id
        await communicator_host.disconnect()
        lobbies = await database_sync_to_async(list)(Lobby.objects.all())
        assert not lobbies

    @pytest.mark.asyncio
    async def test_user_leave_frees_slot(self, lobby_with_slots, test_user):
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        await communicator_user.connect()
        response = await communicator_user.receive_json_from(timeout=1)
        assert response['message']['data']['slot_number'] == 1
        await communicator_user.disconnect()
        empty_slot = await lobby_with_slots.slots.aget(slot_number=1)
        assert lobby_with_slots is not None
        assert empty_slot.player is None

    @pytest.mark.asyncio
    async def test_user_get_notifiсation_when_other_user_leaves(self, lobby_with_slots, create_host_connection, test_user):
        communicator_host = create_host_connection
        await communicator_host.connect()
        response_host = await communicator_host.receive_json_from(timeout=1)
        assert response_host['message']['data']['slot_number'] == 1
        token = jwt.encode(
            {"user_id": test_user.id}, settings.SECRET_KEY, algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        path = f"/ws/lobby/{lobby_with_slots.id}/?token={token}"
        communicator_user = WebsocketCommunicator(
            JWTAuthMiddlewareStack(application), path
        )
        await communicator_user.connect()
        response_user = await communicator_user.receive_json_from(timeout=1)
        assert response_user['message']['data']['slot_number'] == 2
        await communicator_host.receive_json_from(timeout=1)
        await communicator_user.disconnect()
        response_host_leave = await communicator_host.receive_json_from(timeout=1)
        assert response_host_leave["type"] == "lobby_event"
        message = response_host_leave["message"]
        assert message["action"] == "leave_lobby"
        assert message["data"]["slot_number"] == 2
        await communicator_host.disconnect()        


class TestLobbyBusinessLogic:
    """Тесты бизнес-логики лобби"""

    async def test_join_lobby_assigns_free_slot(self, lobby_with_slots, test_user):
        from ws.lobby_handlers.join_handler import handle_join_lobby
        consumer = MockConsumer(test_user, lobby_with_slots.id)
        result = await handle_join_lobby(consumer)
        assert result is not None
        assert result["player_username"] == test_user.username
        assert result["slot_number"] is not None
        assert result["slot_number"] == 1
        assert result["hero_name"] is None
        assert result["ready"] is False

    async def test_join_full_lobby_fails(self, lobby_with_slots, test_multiple_users, test_user):
        from ws.lobby_handlers.join_handler import handle_join_lobby
        consumers = [
            MockConsumer(user, lobby_with_slots.id)
            for user in test_multiple_users
        ]
        for consumer in consumers:
            result = await handle_join_lobby(consumer)
            assert result is not None
            assert result["player_username"] == consumer.scope["user"].username
            assert result["slot_number"] == consumers.index(consumer) + 1
        extra_user = test_user
        extra_consumer = MockConsumer(extra_user, lobby_with_slots.id)
        result = await handle_join_lobby(extra_consumer)
        for user in test_multiple_users:
            slot = await lobby_with_slots.slots.select_related("player").aget(player=user)
            assert slot is not None
            assert slot.player == user
        assert result is None
        assert len(extra_consumer.sent_messages) > 0

    async def test_join_lobby_after_leave(self, lobby_with_slots, test_user, test_multiple_users):
        from ws.lobby_handlers.join_handler import handle_join_lobby
        consumers = [
            MockConsumer(user, lobby_with_slots.id)
            for user in test_multiple_users
        ]
        for consumer in consumers:
            await handle_join_lobby(consumer)
        leave_consumer = consumers[2]
        await leave_consumer.disconnect()
        empty_slot = await lobby_with_slots.slots.aget(slot_number=3)
        assert empty_slot.player is None
        extra_consumer = MockConsumer(test_user, lobby_with_slots.id)
        result = await handle_join_lobby(extra_consumer)
        assert result is not None
        assert result["player_username"] == test_user.username
        assert result["slot_number"] == 3



