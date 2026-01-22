from game_engine.actions.movemant_service import AvailableMovesAction, MoveAction

from ..utils import send_input_error, send_action_result


async def handle_move(consumer, data, session):
    creature_id = data.get("creature_id")
    new_position = tuple(data.get("position", []))
    cost = data.get("cost")
    if not creature_id or not new_position or len(new_position) != 2:
        await send_input_error(consumer, "incorrect_data_move", "creature_id и position обязательны")
        return
    if not cost:
        data['cost'] = 1  # временно
    action = MoveAction(session, data)
    result = action.execute()
    await send_action_result(consumer, session, "move", result)


async def handle_available_moves(consumer, data, session):
    creature_id = data.get("creature_id")
    if not creature_id:
        await send_input_error(consumer, "incorrect_data_available_moves", "creature_id обязателен")
        return
    action = AvailableMovesAction(session, data)
    result = action.execute()
    await send_action_result(consumer, session, "available_moves", result)