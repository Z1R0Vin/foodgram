from rest_framework.pagination import PageNumberPagination


class LimitPagination(PageNumberPagination):
    """Пагинатор с поддержкой параметра limit для фронтенда."""

    page_size_query_param = 'limit'
    page_size = 6
