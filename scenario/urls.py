from rest_framework.routers import DefaultRouter

from scenario.views import ScenarioViewSet
from scenario.apps import ScenarioConfig


app_name = ScenarioConfig.name

router = DefaultRouter()
router.register(r'scenarios', ScenarioViewSet)

urlpatterns = router.urls
