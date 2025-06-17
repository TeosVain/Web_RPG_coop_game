from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.mail import send_mail
from django.utils.encoding import force_bytes

from users.permissions import IsMePermission
from users.serializers import PasswordResetConfirmSerializer
from django.urls import reverse

from api_docs.schemas_users import FEEDBACK_SCHEMA, PASSWORD_RESET_SCHEMA, \
    PASSWORD_RESET_CONFIRM_SCHEMA, USER_RETRIEVE_SCHEMA, USER_UPDATE_SCHEMA, \
    USER_CREATE_SCHEMA, VERIFY_EMAIL_SCHEMA, SUBSCRIBE_SCHEMA
from config.settings import EMAIL_HOST_USER
from users.serializers import UserCreateSerializer, UserSerializer, \
    FeedbackSerializer, PasswordResetRequestSerializer

User = get_user_model()
token_generator = PasswordResetTokenGenerator()


# class VerifyEmailView(View):
#     def get(self, request):
#         uid = request.GET.get("uid")
#         token = request.GET.get("token")
#
#         try:
#             user = User.objects.get(pk=uid)
#         except User.DoesNotExist:
#             return HttpResponseBadRequest("Пользователь не найден")
#
#         if token_generator.check_token(user, token):
#             user.is_active = True
#             user.save()
#             return HttpResponse("Почта успешно подтверждена.")
#         else:
#             return HttpResponseBadRequest("Неверный токен.")


@VERIFY_EMAIL_SCHEMA
class VerifyEmailAPIView(APIView):
    def get(self, request):
        uid = request.query_params.get("uid")
        token = request.query_params.get("token")

        try:
            user = User.objects.get(pk=uid)
        except User.DoesNotExist:
            return Response(
                {"error": "Пользователь не найден"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return Response(
                {"message": "Почта успешно подтверждена"},
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {"error": "Неверный токен"},
                status=status.HTTP_400_BAD_REQUEST
            )


@USER_CREATE_SCHEMA
class UserCreateAPIView(generics.CreateAPIView):
    serializer_class = UserCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()  # здесь возвращается пользовательский объект

        # Сериализуем уже созданного пользователя для ответа
        response_serializer = self.get_serializer(user)

        return Response(
            {
                "message": "A confirmation email has been sent to your inbox",
                "user": response_serializer.data
            },
            status=status.HTTP_201_CREATED
        )


@USER_RETRIEVE_SCHEMA
class UserRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, IsMePermission]


@USER_UPDATE_SCHEMA
class UserUpdateAPIView(generics.UpdateAPIView):
    # parser_classes = [MultiPartParser, FormParser]
    serializer_class = UserSerializer
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, IsMePermission]


@SUBSCRIBE_SCHEMA
class SubscribeAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        user = User.objects.get(pk=request.user.pk)
        if user.is_subscribed:
            user.is_subscribed = not user.is_subscribed
            user.save()
            return Response({"message": "Теперь вы отписаны от новостей"})
        else:
            user.is_subscribed = not user.is_subscribed
            user.save()
            return Response({"message": "Теперь вы подписаны на новости"})


@FEEDBACK_SCHEMA
class FeedbackAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FeedbackSerializer(data=request.data)
        if serializer.is_valid():
            feedback = serializer.save(user=request.user)

            # Отправка уведомления администратору
            send_mail(
                subject=f"Новый отзыв от пользователя {request.user.email}",
                message=f"{feedback.message}",
                from_email=EMAIL_HOST_USER,
                recipient_list=[EMAIL_HOST_USER],
            )

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@PASSWORD_RESET_SCHEMA
class PasswordResetRequestView(APIView):
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.user

        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = PasswordResetTokenGenerator().make_token(user)
            print(token)
            reset_link = f'http://frontend-site.com/reset-password-confirm/{uid}/{token}/'

            send_mail(
                subject='Password Reset',
                message=f'Use this link to reset your password: {reset_link}',
                from_email=EMAIL_HOST_USER,
                recipient_list=[user.email],
            )

        return Response(status=204)


@PASSWORD_RESET_CONFIRM_SCHEMA
class PasswordResetConfirmView(APIView):
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'Password has been reset successfully.'})
