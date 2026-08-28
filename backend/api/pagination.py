"""Модуль кастомной пагинации для API."""

from rest_framework.pagination import PageNumberPagination


class LimitPagination(PageNumberPagination):
    """Пагинатор с поддержкой параметра limit для фронтенда."""

    # Количество элементов на странице по умолчанию.
    page_size = 6
    page_size_query_param = 'limit'
