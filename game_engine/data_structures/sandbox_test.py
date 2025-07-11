from main_data import SessionState
from maps_data import MapData, TileData, TerrainData
from creature_data import HeroData
from player_data import PlayerData


# 1. Создаем объекты Terrain
grass = TerrainData(id=1, name="Трава", sprite=None, is_rigit=False, slow_down_factor=1.0)
swamp = TerrainData(id=2, name="Болото", sprite=None, is_rigit=True, slow_down_factor=2.5)

# 2. Создаем тайлы
tiles = {
    (0, 0): TileData(terrain_id=1, object_id=None,),
    (1, 0): TileData(terrain_id=2, object_id=None,),
    (2, 0): TileData(terrain_id=1, object_id=None,),
    (0, 1): TileData(terrain_id=1, object_id=None,),
    (1, 1): TileData(terrain_id=2, object_id=None,),
    (2, 1): TileData(terrain_id=1, object_id=None,),
}
map_data = MapData(map_size=(3, 2), tiles=tiles)

# 3. Создаем героя и игрока
hero = HeroData(id=1, name="Геральт", player_id=10, position=(0, 0), current_hp=10, is_alive=True)
player = PlayerData(id=10, name="Тимофей", hero=hero)

# 4. Создаем SessionState
session = SessionState(
    session_id=42,
    map_data=map_data,
    players={10: player},
    heroes={1: hero},
    terrains={1: grass, 2: swamp},
)

# 5. Вход в интерактивный режим (можно взаимодействовать с session)
import code
code.interact(local=locals())