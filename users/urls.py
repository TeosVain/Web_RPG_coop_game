from django.urls import path
from users.apps import UsersConfig
from users.views import (
    UserCreateAPIView,
    VerifyEmailAPIView,
    UserRetrieveAPIView,
    UserUpdateAPIView,
    SubscribeAPIView,
    FeedbackAPIView,
    PasswordResetConfirmView,
    PasswordResetRequestView
)

app_name = UsersConfig.name

urlpatterns = [
    path("registration/", UserCreateAPIView.as_view(), name="registration"),
    path("verify_email/", VerifyEmailAPIView.as_view(), name="verify-email"),
    path("profile/<int:pk>/", UserRetrieveAPIView.as_view(), name="profile"),
    path("update/<int:pk>/", UserUpdateAPIView.as_view(), name="user-update"),
    path("subscribe/", SubscribeAPIView.as_view(), name="subscribe"),
    path("feedback/", FeedbackAPIView.as_view(), name="feedback"),
    path('auth/password_reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('auth/password_reset_confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
]