from monsters.apps import MonstersConfig
from django.urls import path

from monsters.views import MonsterRetrieveAPIView, MonsterListAPIView

app_name = MonstersConfig.name

urlpatterns = [
    path(
        "monster/detail/<int:pk>/",
        MonsterRetrieveAPIView.as_view(),
        name="monster-detail"
    ),
    path(
        "monster/list/",
        MonsterListAPIView.as_view(),
        name="monster-list"
    ),
]