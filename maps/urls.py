from rest_framework.routers import DefaultRouter
from .views import (WorldViewSet, MapViewSet)
from maps.apps import MapsConfig

app_name = MapsConfig.name

router = DefaultRouter()
router.register(r'worlds', WorldViewSet)
router.register(r'maps', MapViewSet)

urlpatterns = router.urls
