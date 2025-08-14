from rest_framework import permissions


class IsMePermission(permissions.BasePermission):
    """
    Проверяет, является ли id текущего пользователя равным id объекта,
    к которому пытаемся получить доступ.
    По сути этот permission необходим для того,
    чтобы пользователь мог обновлять данные исключительно своего профиля.
    """

    def has_object_permission(self, request, view, obj):
        return request.user.id == obj.id
