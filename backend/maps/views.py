from rest_framework import viewsets

from maps.models import World, Map, Terrain, Object
from maps.serializers import (
    WorldSerializer, MapReadSerializer,
    MapWriteSerializer, TerrainSerializer, ObjectSerializer,
)


class WorldViewSet(viewsets.ModelViewSet):
    queryset = World.objects.all()
    serializer_class = WorldSerializer


class MapViewSet(viewsets.ModelViewSet):
    queryset = Map.objects.all()
    
    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return MapReadSerializer
        return MapWriteSerializer


class TerrainViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Terrain.objects.all()
    serializer_class = TerrainSerializer


class ObjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Object.objects.all()
    serializer_class = ObjectSerializer
    