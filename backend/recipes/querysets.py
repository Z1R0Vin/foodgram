"""Модуль кастомных QuerySet для моделей приложения recipes."""

from django.db import models
from django.db.models import BooleanField, Exists, OuterRef, Value


class RecipeQuerySet(models.QuerySet):
    """Кастомный QuerySet для модели Recipe."""

    def with_user_annotations(self, user):
        """Добавляет аннотации: в избранном ли рецепт и в корзине ли он."""
        from .models import Favorite, ShoppingCart

        if user.is_anonymous:
            return self.annotate(
                is_favorited=Value(False, output_field=BooleanField()),
                is_in_shopping_cart=Value(False, output_field=BooleanField())
            )

        return self.annotate(
            is_favorited=Exists(
                Favorite.objects.filter(
                    user=user,
                    recipe=OuterRef('pk')
                )
            ),
            is_in_shopping_cart=Exists(
                ShoppingCart.objects.filter(
                    user=user,
                    recipe=OuterRef('pk')
                )
            )
        )
