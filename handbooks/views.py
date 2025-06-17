from django.shortcuts import render
from rest_framework import generics, status
from api_docs.schemas_handhooks import SPAWN_MONSTER_SCHEMA, \
    WORLD_UPDATE_SCHEMA, MOVE_ENTITY_SCHEMA
from handbooks.models import Class, Spell
from handbooks.serializers import (
    ClassSerializer,
    SpellSerializer, MoveEntitySerializer
)


# class MonsterRetrieveAPIView(generics.RetrieveAPIView):
#     serializer_class = MonsterSerializer
#     queryset = Monster.objects.all()


# class MonsterListAPIView(generics.ListAPIView):
#     serializer_class = MonsterSerializer
#     queryset = Monster.objects.all()


class ClassRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = ClassSerializer
    queryset = Class.objects.all()


class ClassListAPIView(generics.ListAPIView):
    serializer_class = ClassSerializer
    queryset = Class.objects.all()


class SpellRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = SpellSerializer
    queryset = Spell.objects.all()


class SpellListAPIView(generics.ListAPIView):
    serializer_class = SpellSerializer
    queryset = Spell.objects.all()


from rest_framework.views import APIView
from rest_framework.response import Response
from .ecs import World, MovementSystem, Entity, Position, Velocity, Health
from rest_framework import serializers


WORLD = World()
MOVEMENT_SYSTEM = MovementSystem()
WORLD.add_system(MOVEMENT_SYSTEM)
ENTITY_ID_COUNTER = 0


@SPAWN_MONSTER_SCHEMA
class SpawnMonsterView(APIView):
    def post(self, request):
        global ENTITY_ID_COUNTER
        monster_id = request.data.get("monster_id")
        x = request.data.get("x", 0)
        y = request.data.get("y", 0)

        monster = Monster.objects.get(id=monster_id)

        entity = Entity()
        entity.id = ENTITY_ID_COUNTER
        ENTITY_ID_COUNTER += 1

        entity.add_component(Position(x, y))
        entity.add_component(Velocity(0, 0))
        entity.add_component(Health(monster.hp_avg, monster.hp_avg))

        WORLD.add_entity(entity)

        return Response({
            "id": entity.id,
            "name": monster.name,
            "position": {"x": x, "y": y},
            "hp": monster.hp_avg
        })


@WORLD_UPDATE_SCHEMA
class WorldUpdateView(APIView):
    def post(self, request):
        WORLD.update()
        result = []
        for entity in WORLD.entities:
            pos = entity.get_component(Position)
            hp = entity.get_component(Health)
            result.append({"id": entity.id, "position": {"x": pos.x, "y": pos.y}, "hp": hp.current})
        return Response(result)


@MOVE_ENTITY_SCHEMA
class MoveEntityView(APIView):
    def post(self, request):
        serializer = MoveEntitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        entity = WORLD.get_entity_by_id(data['entity_id'])
        if entity is None:
            return Response({'error': 'Entity not found'}, status=status.HTTP_404_NOT_FOUND)

        entity.add_component(Velocity(data['vx'], data['vy']))

        WORLD.update()  # это двинет сущность с текущей Velocity

        # Получаем новое положение
        position = entity.get_component(Position)

        return Response({
            'id': entity.id,
            'velocity': {'vx': data['vx'], 'vy': data['vy']},
            'position': {'x': position.x, 'y': position.y} if position else None
        }, status=status.HTTP_200_OK)

