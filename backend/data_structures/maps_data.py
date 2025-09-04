from dataclasses import dataclass, field
from typing import Dict, Tuple, List


@dataclass
class TileData:
    terrain_id: int
    object_id: int | None


@dataclass
class TerrainData:
    id: int
    name: str
    sprite: str | None
    is_rigit: bool
    slow_down_factor: float


@dataclass
class ObjectData:
    id: int
    name: str
    sprite: str | None
    is_passable: bool
    block_vision: bool


@dataclass
class MapData:
    map_size: Tuple[int, int]
    tiles: Dict[Tuple[int, int], TileData] = field(default_factory=dict)
    blocked_tiles: List[Tuple[int, int]] = field(default_factory=list)

    def get_terrain(self, x: int, y: int, terrains: Dict[int, TerrainData]) -> TerrainData | None:
        tile = self.tiles.get((x, y))
        if tile:
            return terrains.get(tile.terrain_id)
        return None
