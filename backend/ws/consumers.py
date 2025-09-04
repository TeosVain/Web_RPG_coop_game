import json
from channels.generic.websocket import AsyncWebsocketConsumer
from game_engine.session_manager import SessionManager
from ws.actions_handlers.actions_router import actions


class GameSessionConsumer(AsyncWebsocketConsumer):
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
            await self.send_json({
                "type": "session_event",
                "event_type": "error",
                "message": {
                    "code": "invalid_json",
                    "detail": "Некорректный формат JSON"
                }
            })
            return

        # 2. Проверка action
        action = data.get("action")
        if not action:
            await self.send_json({
                "type": "session_event",
                "event_type": "error",
                "message": {
                    "code": "missing_action",
                    "detail": "Поле 'action' обязательно"
                }
            })
            return

        # 3. Проверка сессии
        session = self.manager.get(self.session_id)
        if not session:
            await self.send_json({
                "type": "session_event",
                "event_type": "error",
                "message": {
                    "code": "session_not_found",
                    "detail": "Сессия не найдена"
                }
            })
            return

        # 4. Проверка наличия обработчика
        handler = actions.get(action)
        if not handler:
            await self.send_json({
                "type": "session_event",
                "event_type": "error",
                "message": {
                    "code": "unknown_action",
                    "detail": f"Неизвестное действие: {action}"
                }
            })
            return

        # 5. Выполнение действия с отловом ошибок
        try:
            await handler(self, data, session)
        except Exception:
            import traceback
            traceback.print_exc()
            await self.send_json({
                "type": "session_event",
                "event_type": "error",
                "message": {
                    "code": "handler_failed",
                    "detail": f"Ошибка при выполнении действия '{action}'"
                }
            })

    async def notify_session_state(self, session):
        """ Отправить актуальное состояние (при старте или загрузке) """
        current_creature_id = session.initiative_order[session.current_turn_index]

        await self.send_json({
            "type": "session_event",
            "event_type": "update",
            "message": {
                "action": "session_state",
                "data": {
                    "round": session.round,
                    "turn_index": session.current_turn_index,
                    "creature_id": current_creature_id,
                    "initiative_order": session.initiative_order,
                }
            }
        })

    # Вспомогательные методы

    async def group_event(self, **kwargs):
        """ Отправка события всем участникам группы """
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "session_event",   # для Channels
                **kwargs
            }
        )

    async def session_event(self, event):
        """ Метод-обработчик для group_send """
        await self.send_json(event)

    async def send_json(self, data: dict):
        """ Удобный метод для отправки JSON """
        await self.send(text_data=json.dumps(data))