from rest_framework.routers import DefaultRouter
from .views import (RaceViewSet, ClassViewSet, HeroViewSet)
from maps.apps import MapsConfig

app_name = MapsConfig.name

router = DefaultRouter()
router.register(r'race', RaceViewSet)
router.register(r'class', ClassViewSet)
router.register('', HeroViewSet)

urlpatterns = router.urls
