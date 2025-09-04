from ws.actions_handlers.movement_handler import handle_move, handle_available_moves
from ws.actions_handlers.attack_handler import handle_attack
from ws.actions_handlers.main_actions_handler import handle_map
from ws.actions_handlers.turn_handler import handle_end_turn


actions = {
    "move": handle_move,
    "attack": handle_attack,
    "get_map": handle_map,
    "available_moves": handle_available_moves,
    "end_turn": handle_end_turn,
}