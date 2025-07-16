from rest_framework import viewsets
from .models import User
from .serializers import UserSerializer


# ViewSet для работы с User
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()  # Все записи в таблице User
    serializer_class = UserSerializer  # Сериализатор для модели User
