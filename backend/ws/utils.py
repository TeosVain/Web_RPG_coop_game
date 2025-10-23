async def send_input_error(consumer, code: str, detail: str) -> None:
    """
    Отправляет клиенту ошибку валидации входных данных.
    """
    await consumer.send_json({
        "type": "session_event",
        "event_type": "error",
        "message": {
            "code": code,
            "detail": detail,
        }
    })


async def send_action_result(consumer, session, action: str, result: dict) -> None:
    """
    Отправляет результат игрового действия.
    Если result["valid"] == False → отправляем game_error,
    иначе → сохраняем сессию и рассылаем успешное действие.
    """
    if not result.get("valid", True):
        await consumer.send_json({
            "type": "session_event",
            "event_type": "game_error",
            "message": {
                "action": action,
                "data": {**result}
            }
        })
    else:
        consumer.manager.save(session)
        await consumer.group_event(
            type="session_event",
            event_type="action",
            message={
                "action": action,
                "data": {**result}
            }
        )

async def send_lobby_input_error(consumer, code: str, detail: str) -> None:
    """
    Отправляет клиенту ошибку валидации входных данных.
    """
    await consumer.send_json({
        "type": "lobby_event",
        "event_type": "error",
        "message": {
            "code": code,
            "detail": detail,
        }
    })

async def send_lobby_action_result(consumer, action: str, result: dict) -> None:
    await consumer.group_event(
        type="lobby_event",
        event_type="action",
        message={
            "action": action,
            "data": {**result}
        }
    )

async def send_personal_lobby_action_result(consumer, action: str, result: dict) -> None:
    """
    Отправляет клиенту результат усешного действия лично.
    """
    await consumer.send_json({
        "type": "lobby_event",
        "event_type": "action",
        "message": {
            "action": action,
            "result": result,
        }
    })