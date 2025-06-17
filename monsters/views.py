from django.shortcuts import render
from rest_framework import generics

from monsters.models import Monster
from monsters.serializers import MonsterSerializer


class MonsterRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = MonsterSerializer
    queryset = Monster.objects.all()


class MonsterListAPIView(generics.ListAPIView):
    serializer_class = MonsterSerializer
    queryset = Monster.objects.all()
