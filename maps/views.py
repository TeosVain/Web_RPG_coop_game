from rest_framework import viewsets
from .models import World
from .models import Map
from .serializers import WorldSerializer, MapSerializer


class WorldViewSet(viewsets.ModelViewSet):
    print(World)
    print(World.objects)
    queryset = World.objects.all()
    serializer_class = WorldSerializer


class MapViewSet(viewsets.ModelViewSet):
    print(Map)
    print(Map.objects)
    queryset = Map.objects.all()
    serializer_class = MapSerializer

