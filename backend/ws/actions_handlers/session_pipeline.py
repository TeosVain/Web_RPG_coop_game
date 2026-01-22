import json


from ws.actions_handlers.actions_router import actions
from ws.utils import (
    send_input_error, send_action_result,
    send_lobby_input_error, send_lobby_action_result,
)


class SessionPipeline:
    def execute_pipeline(self, consumer, data):
        self.first_level_validate(consumer, data)


    def first_level_validate(self, consumer, data):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            send_input_error(consumer, "invalid_json", "Некорректный формат JSON")
            return
        # 2. Проверка action
        action = data.get("action")
        if not action:
            send_input_error(consumer, "missing_action", "Поле 'action' обязательно")
            return
        # 3. Проверка сессии
        session = consumer.manager.get(consumer.session_id)
        if not session:
            send_input_error(consumer, "session_not_found", "Сессия не найдена")
            return
        # 4. Проверка наличия обработчика
        handler = actions.get(action)
        if not handler:
            send_input_error(consumer, "unknown_action", f"Неизвестное действие: {action}")
            return

            # try:
            #     await handler(self, data, session)
            # except Exception:
            #     import traceback
            #     traceback.print_exc()
            #     send_input_error(self, "handler_failed", f"Ошибка при выполнении действия '{action}'")