from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView

from config.pagination import StandardPagination
from rest_framework.permissions import AllowAny


class GoogleLogin(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    callback_url = "http://127.0.0.1:8000/api/v1/auth/google/"
    client_class = OAuth2Client
    pagination_class = StandardPagination
    permission_classes = [AllowAny]
