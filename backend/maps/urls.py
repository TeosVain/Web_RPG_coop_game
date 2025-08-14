from rest_framework.routers import DefaultRouter
from .views import (WorldViewSet, MapViewSet, TerrainViewSet, ObjectViewSet)
from maps.apps import MapsConfig

app_name = MapsConfig.name

router = DefaultRouter()
router.register(r'worlds', WorldViewSet)
router.register(r'maps', MapViewSet)
router.register(r'terrain', TerrainViewSet, basename='terrain')
router.register(r'objects', ObjectViewSet, basename='objects')

urlpatterns = router.urls
