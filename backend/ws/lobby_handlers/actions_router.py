from .join_handler import handle_join_lobby
from .lobby_handler import leave_lobby, start_game
from .player_actions_handler import set_ready, set_hero, set_not_ready, get_list_heroes


lobby_actions = {
    "join_lobby": handle_join_lobby,
    "leave_lobby": leave_lobby,
    "set_ready": set_ready,
    "set_not_ready": set_not_ready,
    "get_list_heroes": get_list_heroes,
    "set_hero": set_hero,
    "start_game": start_game,
}