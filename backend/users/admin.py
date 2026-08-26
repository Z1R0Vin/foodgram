"""Модуль настройки панели администратора для моделей пользователей и подписок."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Subscribe, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Административная панель для кастомной модели пользователя.

    Наследуется от BaseUserAdmin для сохранения стандартного функционала
    безопасности, работы с паролями и прав доступа Django.
    """

    # Колонки, отображаемые в таблице списка пользователей
    list_display = (
        'id',
        'email',
        'username',
        'first_name',
        'last_name',
    )
    # Колонки, отображаемые в таблице списка пользователей
    search_fields = ('username', 'email')
    # Фильтры в правой панели для быстрой сортировки пользователей
    list_filter = ('is_staff', 'is_superuser', 'is_active')


@admin.register(Subscribe)
class SubscribeAdmin(admin.ModelAdmin):
    """Административная панель для управления подписками пользователей."""

    # Колонки, отображаемые в таблице списка подписок
    list_display = ('id', 'user', 'author')
    # Поиск по связанным полям через двойное подчеркивание
    search_fields = ('user__username', 'author__username')
