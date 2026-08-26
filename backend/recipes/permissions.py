"""Модуль кастомных прав доступа для API."""

from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Кастомное разрешение: чтение доступно всем, изменение — только автору."""

    def has_permission(self, request, view):
        """Проверяет общие права доступа к эндпоинту."""
        return (request.method in
                permissions.SAFE_METHODS or request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        """Проверяет права доступа к конкретному объекту (записи в БД)."""
        return (request.method in
                permissions.SAFE_METHODS or obj.author == request.user)
