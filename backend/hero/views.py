from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from config.pagination import StandardPagination
from config.permissions import IsOwnerOrReadOnly, AdminOrReadOnly
from .models import Race, CharacterClass, Hero
from .serializers import RaceSerializer, CharacterClassSerializer, HeroSerializer


# ViewSet для работы с Race
class RaceViewSet(viewsets.ModelViewSet):
    queryset = Race.objects.all()  # Все записи в таблице Race
    serializer_class = RaceSerializer  # Сериализатор для модели Race
    pagination_class = StandardPagination
    permission_classes = [AdminOrReadOnly]


# ViewSet для работы с Class
class ClassViewSet(viewsets.ModelViewSet):
    queryset = CharacterClass.objects.all()  # Все записи в таблице Class
    serializer_class = CharacterClassSerializer  # Сериализатор для модели Class
    pagination_class = StandardPagination
    permission_classes = [AdminOrReadOnly]


# ViewSet для работы с Hero
class HeroViewSet(viewsets.ModelViewSet):
    queryset = Hero.objects.select_related('race', 'hero_class', 'user').all()  # Все записи в таблице Hero
    serializer_class = HeroSerializer  # Сериализатор для модели Hero
    pagination_class = StandardPagination
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
