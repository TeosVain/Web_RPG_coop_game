from dj_rest_auth.registration.serializers import RegisterSerializer
from rest_framework import serializers


class CustomRegisterSerializer(RegisterSerializer):
    username = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    light_theme = serializers.BooleanField(required=False, default=False)
    dark_theme = serializers.BooleanField(required=False, default=True)
    avatar = serializers.ImageField(required=False, allow_null=True)
    is_subscribed = serializers.BooleanField(required=False, default=False)

    def get_cleaned_data(self):
        return {
            'username': self.validated_data.get('username', ''),
            'email': self.validated_data.get('email', ''),
            'password1': self.validated_data.get('password1', ''),
            'light_theme': self.validated_data.get('light_theme', False),
            'dark_theme': self.validated_data.get('dark_theme', True),
            'avatar': self.validated_data.get('avatar', None),
            'is_subscribed': self.validated_data.get('is_subscribed', False),
        }
    
    @property
    def _has_phone_field(self):
        return False
