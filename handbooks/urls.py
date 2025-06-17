from django.urls import path
from handbooks.views import (
    # MonsterRetrieveAPIView,
    # MonsterListAPIView,
    ClassRetrieveAPIView,
    ClassListAPIView,
    SpellRetrieveAPIView,
    SpellListAPIView,
    SpawnMonsterView,
    WorldUpdateView, MoveEntityView,
)
from handbooks.apps import HandbooksConfig

app_name = HandbooksConfig.name

urlpatterns = [
    # path(
    #     "monster/detail/<int:pk>/",
    #     MonsterRetrieveAPIView.as_view(),
    #     name="monster-detail"
    # ),
    # path("monster/list/", MonsterListAPIView.as_view(), name="monster-list"),
    path(
        "class/detail/<int:pk>/",
        ClassRetrieveAPIView.as_view(),
        name="class-detail"
    ),
    path(
        "class/list/",
        ClassListAPIView.as_view(),
        name="class-list"
    ),
    path(
        "spell/detail/<int:pk>/",
        SpellRetrieveAPIView.as_view(),
        name="spell-retrieve"
    ),
    path(
        "spell/list/",
        SpellListAPIView.as_view(),
        name="spell-list"
    ),
    path('spawn_monster/', SpawnMonsterView.as_view(), name="spawn-monster"),
    path('world_update/', WorldUpdateView.as_view(), name="world-update"),
    path("move_entity/", MoveEntityView.as_view(), name="move-entity"),
]


