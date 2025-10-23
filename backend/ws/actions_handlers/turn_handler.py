from game_engine.actions.turn_service import EndTurnAction

from ..utils import send_input_error, send_action_result

# Функции не готовы и не соответствуют текущей архитектуре и сетевому стандарту.
# async def notify_new_turn(consumer, turn_number: int, creature_id: int):
#     await consumer.group_event(
#         event="new_turn",
#         turn_number=turn_number,
#         creature_id=creature_id
#     )

# async def notify_new_round(consumer, round_number: int):
#     await consumer.group_event(
#         event="new_round",
#         round_number=round_number
#     )

async def handle_end_turn(consumer, data, session):
    actor_id = data.get("actor_id")
    if not actor_id:
        await send_input_error(consumer, "incorrect_data_end_turn", "actor_id обязательны")
        return
    action = EndTurnAction(session, data)
    result = action.execute()
    await send_action_result(consumer, session, "end_turn", result)
