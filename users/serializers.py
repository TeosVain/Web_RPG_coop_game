from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.urls import reverse

from config.settings import EMAIL_HOST_USER
from users.models import User, Feedback


class UserCreateSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "nickname",
            "avatar",
            "password",
            "password2",
        )

    def validate(self, attrs):
        password2 = attrs.get("password2")
        password = attrs.get("password")
        if password2 != password:
            raise serializers.ValidationError("passwords do not match")

        # dark_theme = attrs.get("dark_theme")
        # light_theme = attrs.get("light_theme")
        # if dark_theme and light_theme:
        #     raise serializers.ValidationError(
        #         "Cannot enable both light and dark themes."
        #     )

        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.is_active = False
        user.save()

        token_generator = PasswordResetTokenGenerator()
        token = token_generator.make_token(user)

        confirmation_url = f"http://127.0.0.1:8000/{reverse("users:verify-email")}?uid={user.pk}&token={token}"

        send_mail(
            subject="Confirm your email",
            message=f"Please follow the link to confirm: {confirmation_url}",
            from_email=EMAIL_HOST_USER,
            recipient_list=[user.email],
        )

        return user


class UserSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(required=False)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "nickname",
            "light_theme",
            "dark_theme",
            "is_subscribed",
            "avatar",
            "password"
        )


class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ['message', 'created_at']
        read_only_fields = ['created_at']


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            self.user = User.objects.get(email=value)
        except User.DoesNotExist:
            # Безопасный ответ
            self.user = None
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField()
    new_password2 = serializers.CharField()

    def validate(self, attrs):
        uidb64 = attrs.get('uid')
        token = attrs.get('token')
        new_password = attrs.get('new_password')
        new_password2 = attrs.get("new_password2")

        if new_password != new_password2:
            raise serializers.ValidationError("пароли не совпадают")

        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError):
            raise serializers.ValidationError({'uid': 'Invalid UID.'})

        if not PasswordResetTokenGenerator().check_token(user, token):
            raise serializers.ValidationError({'token': 'Invalid or expired token.'})

        self.user = user  # Сохраняем пользователя для метода save()
        return attrs

    def save(self):
        self.user.set_password(self.validated_data['new_password'])
        self.user.save()
