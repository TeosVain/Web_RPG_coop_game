from rest_framework import viewsets

from config.permissions import AdminOrReadOnly
from maps.models import World, Map, Terrain, Object
from maps.serializers import (
    WorldSerializer, MapReadSerializer,
    MapWriteSerializer, TerrainSerializer, ObjectSerializer,
)


class WorldViewSet(viewsets.ModelViewSet):
    queryset = World.objects.all()
    serializer_class = WorldSerializer
    permission_classes = [AdminOrReadOnly]


class MapViewSet(viewsets.ModelViewSet):
    queryset = Map.objects.all()
    permission_classes = [AdminOrReadOnly]

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return MapReadSerializer
        return MapWriteSerializer


class TerrainViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Terrain.objects.all()
    serializer_class = TerrainSerializer
    permission_classes = [AdminOrReadOnly]


class ObjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Object.objects.all()
    serializer_class = ObjectSerializer
    permission_classes = [AdminOrReadOnly]
