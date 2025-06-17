from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema, OpenApiRequest,
)
from rest_framework.response import Response
from rest_framework import status

from users.serializers import FeedbackSerializer, \
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer, \
    UserSerializer, UserCreateSerializer

FEEDBACK_SCHEMA = extend_schema(
    summary="Отправка сообщения по улучшению сайта",
    tags=["Обратная связь"],
    request=FeedbackSerializer,
    description="Эндпоинт для отправки обратной связи пользователями.\n\n"
                "Требуется лишь `message`.",
    responses={
        status.HTTP_201_CREATED: FeedbackSerializer,
        status.HTTP_401_UNAUTHORIZED:
            OpenApiResponse(
                description="Учетные данные не были предоставлены"
            )
    },
)


PASSWORD_RESET_SCHEMA = extend_schema(
    summary="Отправка ссылки для сброса пароля на почту",
    tags=["Сброс пароля"],
    request=PasswordResetRequestSerializer,
    description="Эндпоинт для отправки ссылки на почту для сброса пароля.\n\n"
                "В теле указывается только `email`.\n\n"
                "Возвращает 204 код при успешном обращении\n\n"
                "к данному эндпоинту.",
    responses={
        status.HTTP_204_NO_CONTENT: None
    }
)


PASSWORD_RESET_CONFIRM_SCHEMA = extend_schema(
    summary="Ввод нового пароля",
    tags=["Сброс пароля"],
    request=PasswordResetConfirmSerializer,
    description="Эндпоинт для ввода нового пароля.\n\n"
                "Фронтенд должен возвращать на бэк `uid` и `token`\n\n "
                "из ссылки. В поле `uid` передается id пользователя\n\n"
                "в закодированном виде(в ссылке uid как раз закодирован).\n\n"
                "Поля `new_password` и `new_password2` заполняются\n\n"
                "пользователем.",
    responses={
        status.HTTP_200_OK: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Пароль успешно сброшен.",
            examples=[
                OpenApiExample(
                    'Success Example',
                    value={'detail': 'Password has been reset successfully.'},
                    status_codes=['200']
                )
            ]
        ),
        status.HTTP_400_BAD_REQUEST:
            OpenApiResponse(
                description="Невалидный токен/uid или введенные пароли\n\n"
                            "не совпадают."
            )
    }
)

USER_RETRIEVE_SCHEMA = extend_schema(
    summary="Детали профиля пользователя",
    tags=["User CRUD"],
    request=UserSerializer,
    description="Эндпоинт 'профиль пользователя'.\n\n",
    responses={
        status.HTTP_200_OK: UserSerializer,
        status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description="Учетные данные не были предоставлены"
            ),
        status.HTTP_403_FORBIDDEN: OpenApiResponse(
                description="Недостаточно прав"
            ),

    }
)

USER_UPDATE_SCHEMA = extend_schema(
    summary="Обновление профиля пользователя",
    tags=["User CRUD"],
    request=UserSerializer,
    description="Эндпоинт для обновления данных профиля пользователя\n\n"
                "`light_theme` и `dark_theme` не могут одновременно\n\n"
                "быть 'true' или одновременно 'false'.\n\n"
                "В поле 'avatar' передается ссылка на изображение\n\n",
    responses={
        status.HTTP_200_OK: UserSerializer,
        status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
            description="Учетные данные не были предоставлены"
        ),
        status.HTTP_403_FORBIDDEN: OpenApiResponse(
            description="Недостаточно прав"
        ),
        status.HTTP_404_NOT_FOUND: OpenApiResponse(
            description="Нет такого пользователя(несуществующий id)"
        )
    }
)

USER_CREATE_SCHEMA = extend_schema(
    summary="Регистрация пользователя",
    tags=["User CRUD"],
    request=UserCreateSerializer,
    description="Эндпоинт для создания пользователя\n\n"
                "в БД(регистрация пользователя).\n\n"
                "При успешном обращении к данному эндпоинту пользователь\n\n"
                "еще неактивен. Для того, чтобы аккаунт стал активным - \n\n"
                "обратитесь к verify_email эндпоинту.\n\n",
    responses={
        status.HTTP_201_CREATED: UserCreateSerializer,
        status.HTTP_400_BAD_REQUEST: UserCreateSerializer,
    },
    examples=[
        OpenApiExample(
            name="Некорректный аватар",
            value={
                "avatar": ["Загруженный файл не является корректным файлом."]
            },
            response_only=True,
            status_codes=["400"]
        ),
        OpenApiExample(
            name="Пароли не совпадают",
            value={
                "non_field_errors": ["passwords do not match"]
            },
            response_only=True,
            status_codes=["400"]
        ),
        OpenApiExample(
            name="Неправильный адрес почты",
            value={
                "email": ["Введите правильный адрес электронной почты."]
            },
            response_only=True,
            status_codes=["400"]
        ),
    ]
)

VERIFY_EMAIL_SCHEMA = extend_schema(
    summary="Верификация почты",
    tags=["User CRUD"],
    description="Эндпоинт для верификации почты пока нет ссылки от фронта\n\n"
                "По сути это ссылка, которая приходит на почту\n\n"
                "при регистрации. То есть при обращении к данному эндпоинту\n\n"
                "с правильными uid и token в параметрах пользователь\n\n"
                "становится активным.\n\n"
                "Эта ссылка создается в registration/ эндпоинте."
)

SUBSCRIBE_SCHEMA = extend_schema(
    summary="Подписка на новости",
    tags=["Подписка на новости"],
    description="Кнопка для смены флага is_subscribed у пользователя.\n\n"
                "Если is_subscribed=True - пользователь подписан на рассылку.\n\n"
                "Подписку может оформить пользователь только сам себе.",
    responses={
        status.HTTP_200_OK: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Успешная подписка или отписка",
            examples=[
                OpenApiExample(
                    name="Отписка от новостей",
                    value={"message": "Теперь вы отписаны от новостей"},
                    response_only=True,
                    status_codes=["200"]
                ),
                OpenApiExample(
                    name="Подписка на новости",
                    value={"message": "Теперь вы подписаны на новости"},
                    response_only=True,
                    status_codes=["200"]
                ),
            ]
        ),
        status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
            description="Учетные данные не были предоставлены"
        )
    },
)
