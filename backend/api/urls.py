"""Модуль маршрутизации."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import IngredientViewSet, RecipeViewSet, TagViewSet, UserViewSet

app_name = 'api'

# Инициализируем роутер для автоматической генерации эндпоинтов.
router_v1 = DefaultRouter()

# Регистрируем вьюсеты в роутере с соответствующими префиксами.
router_v1.register('tags', TagViewSet, basename='tags')
router_v1.register('ingredients', IngredientViewSet, basename='ingredients')
router_v1.register('recipes', RecipeViewSet, basename='recipes')
router_v1.register('users', UserViewSet, basename='users')

urlpatterns = [
    # Подключаем все сгенерированные роутером URL-адреса.
    path('', include(router_v1.urls)),
]
