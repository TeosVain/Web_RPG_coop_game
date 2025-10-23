from rest_framework import viewsets

from config.pagination import StandardPagination
from config.permissions import AdminOrReadOnly
from .models import Monster
from .serializers import MonsterSerializer


# ViewSet для работы с Monster
class MonsterViewSet(viewsets.ModelViewSet):
    queryset = Monster.objects.all()  # Все записи в таблице Monster
    serializer_class = MonsterSerializer  # Сериализатор для модели Monster
    pagination_class = StandardPagination
    permission_classes = [AdminOrReadOnly]
