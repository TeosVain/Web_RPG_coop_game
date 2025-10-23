from game_engine.actions.attack_service import AttackAction

from ..utils import send_input_error, send_action_result


async def handle_attack(consumer, data, session):
    attacker_id = data.get("attacker_id")
    target_id = data.get("target_id")
    if not attacker_id or not target_id:
        await send_input_error(consumer, "incorrect_data_attack", "attacker_id и target_id обязательны")
        return
    action = AttackAction(session, data)
    result = action.execute()
    await send_action_result(consumer, session, "attack", result)