"""Модуль кастомных прав доступа для API."""

from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Разрешает чтение всем, а изменение только автору или авторизованным."""

    def has_permission(self, request, view):
        """Проверяет общие права на уровне всего запроса."""
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, recipe):
        """Проверяет права на доступ к конкретному объекту."""
        return (
            request.method in permissions.SAFE_METHODS
            or recipe.author == request.user
        )
