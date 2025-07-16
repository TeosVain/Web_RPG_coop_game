from rest_framework.routers import DefaultRouter
from .views import (RaceViewSet, ClassViewSet, HeroViewSet)
from hero.apps import HeroConfig

app_name = HeroConfig.name

router = DefaultRouter()
router.register(r'race', RaceViewSet)
router.register(r'class', ClassViewSet)
router.register('', HeroViewSet)

urlpatterns = router.urls
