import json
from channels.generic.websocket import AsyncWebsocketConsumer

from game_engine.session_manager import SessionManager
from ws.actions_handlers.actions_router import actions
from ws.lobby_handlers.actions_router import lobby_actions
from ws.lobby_handlers.join_handler import handle_join_lobby
from ws.utils import (
    send_input_error, send_action_result,
    send_lobby_input_error, send_lobby_action_result,
)
from ws.lobby_handlers.lobby_handler import _cleanup_player


class CustomAsyncWebsocketConsumer(AsyncWebsocketConsumer):
    async def group_event(self, **kwargs):
        """ Отправка события всем участникам группы """
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "session_event",
                **kwargs
            }
        )

    async def session_event(self, event):
        """ Обработчик событий для group_send """
        await self.send_json(event)

    async def lobby_event(self, event):
        """ Обработчик событий для group_send """
        await self.send_json(event)

    async def send_json(self, data: dict):
        """ Удобная обёртка для отправки JSON """
        await self.send(text_data=json.dumps(data))


class GameSessionConsumer(CustomAsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session_id = None
        self.group_name = None
        self.manager = SessionManager()

    async def connect(self):
        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]
        self.group_name = f"session_{self.session_id}"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Сообщение об успешном подключении
        await self.send_json({
            "type": "session_event",
            "event_type": "connected",
            "message": {
                "session_id": self.session_id
            }
        })

        # Если сессия уже существует — отправляем её состояние
        session = self.manager.get(self.session_id)
        if session:
            await self.notify_session_state(session)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        # 1. Проверка JSON
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            send_input_error(self, "invalid_json", "Некорректный формат JSON")
            return

        # 2. Проверка action
        action = data.get("action")
        if not action:
            send_input_error(self, "missing_action", "Поле 'action' обязательно")
            return

        # 3. Проверка сессии
        session = self.manager.get(self.session_id)
        if not session:
            send_input_error(self, "session_not_found", "Сессия не найдена")
            return

        # 4. Проверка наличия обработчика
        handler = actions.get(action)
        if not handler:
            send_input_error(self, "unknown_action", f"Неизвестное действие: {action}")
            return

        # 5. Выполнение действия с отловом ошибок
        try:
            await handler(self, data, session)
        except Exception:
            import traceback
            traceback.print_exc()
            send_input_error(self, "handler_failed", f"Ошибка при выполнении действия '{action}'")

    async def notify_session_state(self, session):
        """ Отправить актуальное состояние (при старте или загрузке) """
        current_creature_id = session.initiative_order[session.current_turn_index]
        creature = session.creatures.get(current_creature_id)
        send_action_result(self, session, "session_state", {
            "valid": True,
            "round": session.round,
            "turn_index": session.current_turn_index,
            "creature_id": current_creature_id,
            "initiative_order": session.initiative_order,
            "player_id": creature.player_id,
        })


class LobbyConsumer(CustomAsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.lobby_id = None
        self.group_name = None

    async def connect(self):
        await self.accept()
        self.lobby_id = self.scope["url_route"]["kwargs"]["lobby_id"]
        self.group_name = f"lobby_{self.lobby_id}"
        result = await handle_join_lobby(self)
        if not result:
            await self.close()
            return
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await send_lobby_action_result(self, "join_lobby", result)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        await _cleanup_player(self)

    async def lobby_closed_event(self, event):
        await self.send_json({
            "type": "lobby_event",
            "event_type": "lobby_closed",
            "message": {
                "lobby_id": event["lobby_id"],
                "reason": event["reason"]
            }
        })
        await self.close()

    async def receive(self, text_data):
        """ Базовый приём входящих сообщений """
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            await send_lobby_input_error(self, "invalid_json", "Некорректный формат JSON")
            return
        action = data.get("action")
        if not action:
            await send_lobby_input_error(self, "missing_action", "Поле 'action' обязательно")
            return
        handler = lobby_actions.get(action)
        if not handler:
            await send_lobby_input_error(self, "unknown_action", f"Неизвестное действие: {action}")
            return
        try:
            await handler(self, data)
        except Exception:
            import traceback
            traceback.print_exc()
            await send_lobby_input_error(self, "handler_failed", f"Ошибка при выполнении действия '{action}'")