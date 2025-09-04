from game_engine.session_manager import SessionManager

from data_structures.main_data import SessionState
from data_structures.creature_data import CreatureData
from data_structures.maps_data import TileData, MapData

from scenario.models import Session


def init_structures(session_orm: Session):
    '''Инициализация структур данных для сессии. 
    Вызывается при создании новой сессии автоматически и
    сохраняет состояние сессии в Redis.
    '''
    scenario = session_orm.scenario
    map_obj = scenario.map
    map_size = (map_obj.width, map_obj.height)

    # Tiles
    tiles = {
        (t.x, t.y): TileData(
            terrain_id=t.terrain.id,
            object_id=t.object.id if t.object else None
        )
        for t in map_obj.tiles.all()
    }
    map_data = MapData(map_size=map_size, tiles=tiles)

    # Словарь для всех существ в сессии
    creatures = {}

    # Добавляем героев
    for hero_session in session_orm.sessionhero_set.all():
        hero_scenario = hero_session.session.scenario.scenariohero_set.get(hero=hero_session.hero)
        creatures[hero_session.session_creature_id] = CreatureData(
            id=hero_session.session_creature_id,
            name=hero_session.hero.name,
            position=(hero_scenario.position_x, hero_scenario.position_y),
            current_hp=hero_session.current_hp,
            max_hp=hero_session.hero.hit_points,
            armor_class=hero_session.hero.armor_class,
            initiative=hero_session.hero.initiative,
            speed=hero_session.hero.speed,
            attack=hero_session.hero.attack,
            attack_range=hero_session.hero.attack_range,
            abilities=hero_session.hero.abilities,
            player_id=session_orm.player.id,
            is_alive=hero_session.is_alive
        )

    # Добавляем монстров
    for monster_session in session_orm.sessionmonster_set.all():
        monster_scenario = monster_session.session.scenario.scenariomonster_set.get(monster=monster_session.monster)
        creatures[monster_session.session_creature_id] = CreatureData(
            id=monster_session.session_creature_id,
            name=monster_session.monster.name,
            position=(monster_scenario.position_x, monster_scenario.position_y),
            current_hp=monster_session.current_hp,
            max_hp=monster_session.monster.hit_points,
            armor_class=monster_session.monster.armor_class,
            initiative=monster_session.monster.initiative,
            speed=monster_session.monster.speed,
            attack=monster_session.monster.attack,
            attack_range=monster_session.monster.attack_range,
            abilities=monster_session.monster.abilities,
            player_id=None,
            is_alive=monster_session.is_alive
        )
    # Формируем список заблокированных тайлов существами (и потом будут еще обьекты после рефакторинга)
    blocked_tiles = list()
    for creature in creatures.values():
        blocked_tiles.append(creature.position)
    map_data.blocked_tiles = blocked_tiles

    # Формируем состояние сессии
    session_state = SessionState(
        session_id=session_orm.id,
        map_data=map_data,
        creatures=creatures
    )
    alive_creatures = [c for c in session_state.creatures.values() if c.is_alive]
    # сортировка по инициативе, от большего к меньшему
    sorted_creatures = sorted(alive_creatures, key=lambda c: c.initiative or 0, reverse=True)
    session_state.initiative_order = [c.id for c in sorted_creatures]
    session_state.current_turn_index = 0
    session_state.round = 1

    SessionManager().save(session_state)

    return session_state