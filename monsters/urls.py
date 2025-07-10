from rest_framework.routers import DefaultRouter

from monsters.apps import MonstersConfig
from monsters.views import MonsterViewSet

app_name = MonstersConfig.name

router = DefaultRouter()

router.register('', MonsterViewSet)

urlpatterns = router.urls
