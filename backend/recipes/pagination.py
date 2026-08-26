"""Модуль кастомной пагинации для API."""
from rest_framework.pagination import PageNumberPagination


class CustomPagination(PageNumberPagination):
    """Кастомный пагинатор с поддержкой параметра limit для фронтенда."""

    # Можно менять количество элементов на странице.
    page_size_query_param = 'limit'
    # Количество элементов на странице по умолчанию.
    page_size = 6
