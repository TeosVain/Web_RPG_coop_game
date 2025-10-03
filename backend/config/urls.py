from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularSwaggerView, SpectacularRedocView, \
    SpectacularAPIView
from scenario.views import session_game_page, lobby_game_page


shema_patterns = [   
    path("", SpectacularAPIView.as_view(), name="schema"),
    path(
        "swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui"
    ),
    path(
        "redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc"
    ),
]

api_v1__patterns = [
    path("auth/", include("users.urls", namespace="users")),
    path("heroes/", include("hero.urls", namespace="heroes")),
    path("maps/", include("maps.urls", namespace="maps")),
    path('monsters/', include("monsters.urls", namespace="monsters")),
    path('scenarios/', include("scenario.urls", namespace="scenario")),
    path('schema/', include(shema_patterns)),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_v1__patterns)),
    path('session/<int:session_id>/', session_game_page, name='session_game_page'),
    path('lobby/<int:lobby_id>/', lobby_game_page, name='lobby_page.html'),
]
