from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from rest_framework import status

from handbooks.serializers import MoveEntitySerializer

SPAWN_MONSTER_SCHEMA = extend_schema(
    summary="Создание ECS-сущности монстра",
    tags=["ECS"],
    description=(
        "Создает боевую сущность в ECS-мире на основе монстра из БД.\n\n"
        "- `monster_id`: ID монстра в БД\n"
        "- `x`, `y`: начальные координаты\n\n"
        "Возвращает ID сущности, её позицию и HP."
    ),
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "monster_id": {"type": "integer"},
                "x": {"type": "integer", "default": 0},
                "y": {"type": "integer", "default": 0}
            },
            "required": ["monster_id"]
        }
    },
    responses={
        status.HTTP_200_OK: OpenApiResponse(
            description="Сущность успешно создана",
            examples=[
                OpenApiExample(
                    name="Пример успешного создания",
                    value={
                        "id": 1,
                        "name": "Goblin",
                        "position": {"x": 0, "y": 0},
                        "hp": 30
                    },
                    response_only=True,
                    status_codes=["200"]
                )
            ]
        ),
        status.HTTP_404_NOT_FOUND: OpenApiResponse(
            description="Монстр с таким ID не найден"
        )
    }
)


WORLD_UPDATE_SCHEMA = extend_schema(
    summary="Обновление ECS-мира (тик)",
    tags=["ECS"],
    description=(
        "Запускает игровой тик: все сущности перемещаются в соответствии с их компонентами Velocity.\n\n"
        "Возвращает обновленные позиции и здоровье всех сущностей."
    ),
    responses={
        status.HTTP_200_OK: OpenApiResponse(
            description="Состояние мира после тика",
            examples=[
                OpenApiExample(
                    name="Пример ответа",
                    value=[
                        {"id": 1, "position": {"x": 1, "y": 0}, "hp": 30},
                        {"id": 2, "position": {"x": 4, "y": 5}, "hp": 45}
                    ],
                    response_only=True,
                    status_codes=["200"]
                )
            ]
        )
    }
)


MOVE_ENTITY_SCHEMA = extend_schema(
    summary="Передвинуть сущность (установить Velocity)",
    tags=["ECS"],
    request=MoveEntitySerializer,
    responses={
        status.HTTP_200_OK: OpenApiResponse(
            description="Velocity успешно обновлена"
        ),
        status.HTTP_404_NOT_FOUND: OpenApiResponse(
            description="Сущность не найдена"
        )
    }
)