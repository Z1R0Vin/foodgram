"""Вьюсетов для управления user, tag, ингредиентами и рецептами."""

from django.contrib.auth import get_user_model
from django.db.models import F, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django_filters.rest_framework import DjangoFilterBackend
from djoser.views import UserViewSet as DjoserUserViewSet
from recipes.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                            ShoppingCart, Tag)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import SAFE_METHODS, IsAuthenticated
from rest_framework.response import Response
from users.models import Subscribe

from .filters import IngredientFilter, RecipeFilter
from .pagination import LimitPagination
from .permissions import IsAuthorOrReadOnly
from .serializers import (FavoriteSerializer, IngredientSerializer,
                          RecipeCreateSerializer, RecipeReadSerializer,
                          ShoppingCartSerializer, SubscribeSerializer,
                          SubscriptionCreateSerializer, TagSerializer)

User = get_user_model()


class BaseReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    """Базовый вьюсет для тегов и ингредиентов без пагинации."""

    pagination_class = None


class UserViewSet(DjoserUserViewSet):
    """Вьюсет пользователей с логикой подписок и управления аватаром."""

    pagination_class = LimitPagination

    def get_permissions(self):
        """Запрещаем анонимам обращаться к своему профилю (ошибка 500)."""
        if self.action == 'me':
            return (IsAuthenticated(),)
        return super().get_permissions()

    @action(
        detail=False,
        methods=['put', 'delete'],
        permission_classes=(IsAuthenticated,),
        url_path='me/avatar',
    )
    def avatar(self, request):
        """Добавляет или удаляет аватар текущего пользователя."""
        user = request.user
        if request.method == 'PUT':
            serializer = self.get_serializer(
                user,
                data=request.data,
                partial=True,
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_200_OK,
            )
        if not user.avatar:
            raise ValidationError({'errors': 'Аватар уже удален/отсутствует.'})
        user.avatar.delete(save=True)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=False,
        methods=['get'],
        permission_classes=(IsAuthenticated,),
    )
    def subscriptions(self, request):
        """Возвращает список авторов, на которых подписан текущий юзер."""
        queryset = User.objects.filter(subscribers__user=request.user)
        page = self.paginate_queryset(queryset)
        serializer = SubscribeSerializer(
            page,
            many=True,
            context={'request': request},
        )
        return self.get_paginated_response(serializer.data)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=(IsAuthenticated,),
    )
    def subscribe(self, request, id=None):
        """Подписка на автора (POST) или отписка от него (DELETE)."""
        author = get_object_or_404(User, id=id)

        if request.method == 'POST':
            data = {'user': request.user.id, 'author': author.id}
            serializer = SubscriptionCreateSerializer(
                data=data,
                context={'request': request},
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        deleted_count, _ = Subscribe.objects.filter(
            user=request.user,
            author=author,
        ).delete()

        if not deleted_count:
            raise ValidationError(
                {'errors': 'Вы не подписаны на этого пользователя!'}
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class TagViewSet(BaseReadOnlyViewSet):
    """Вьюсет для просмотра тегов."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class IngredientViewSet(BaseReadOnlyViewSet):
    """Вьюсет для просмотра и фильтрации ингредиентов."""

    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = IngredientFilter


class RecipeViewSet(viewsets.ModelViewSet):
    """Вьюсет для управления рецептами, избранным и корзиной покупок."""

    queryset = Recipe.objects.all()
    pagination_class = LimitPagination
    permission_classes = (IsAuthorOrReadOnly,)
    filter_backends = (DjangoFilterBackend,)
    filterset_class = RecipeFilter

    def get_queryset(self):
        """Возвращает кверисет с уже добавленными аннотациями."""
        return super().get_queryset().with_user_annotations(self.request.user)

    def get_serializer_class(self):
        """Выбирает сериализатор в зависимости от метода запроса."""
        if self.request.method in SAFE_METHODS:
            return RecipeReadSerializer
        return RecipeCreateSerializer

    def _add_to_list(self, request, pk, serializer_class):
        """Вспомогательный метод для добавления рецепта в избранное/покупки."""
        recipe = get_object_or_404(Recipe, id=pk)
        data = {'user': request.user.id, 'recipe': recipe.id}
        serializer = serializer_class(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _remove_from_list(self, request, pk, model):
        """Вспомогательный метод для удаления рецепта из списка."""
        deleted_count, _ = model.objects.filter(
            user=request.user,
            recipe_id=pk
        ).delete()

        if deleted_count:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(
            {'errors': 'Рецепт не был добавлен.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=(IsAuthenticated,),
    )
    def favorite(self, request, pk=None):
        """Добавляет рецепт в избранное или удаляет из него."""
        if request.method == 'POST':
            return self._add_to_list(request, pk, FavoriteSerializer)
        return self._remove_from_list(request, pk, Favorite)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=(IsAuthenticated,),
    )
    def shopping_cart(self, request, pk=None):
        """Добавляет рецепт в список покупок или удаляет из него."""
        if request.method == 'POST':
            return self._add_to_list(request, pk, ShoppingCartSerializer)
        return self._remove_from_list(request, pk, ShoppingCart)

    @action(
        detail=False,
        methods=['get'],
        permission_classes=(IsAuthenticated,),
    )
    def download_shopping_cart(self, request):
        """Формирует и отдает текстовый файл со списком покупок."""
        ingredients = (
            RecipeIngredient.objects.filter(
                recipe__shopping_cart__user=request.user,
            )
            .values(
                name=F('ingredient__name'),
                measurement_unit=F('ingredient__measurement_unit')
            )
            .annotate(amount=Sum('amount'))
            .order_by('name')
        )
        shopping_list = 'Список покупок:\n\n' + '\n'.join(
            f"{item['name']} - {item['amount']} {item['measurement_unit']}"
            for item in ingredients
        )
        response = HttpResponse(
            shopping_list,
            content_type='text/plain',
        )
        response['Content-Disposition'] = (
            'attachment; filename="shopping_cart.txt"'
        )
        return response

    @action(
        detail=True,
        methods=['get'],
        url_path='get-link',
    )
    def get_short_link(self, request, pk=None):
        """Генерирует и возвращает короткую ссылку на рецепт."""
        recipe = self.get_object()
        short_url = reverse('recipe_short_link', args=[recipe.id])
        short_link = request.build_absolute_uri(short_url)
        return Response({'short-link': short_link})
