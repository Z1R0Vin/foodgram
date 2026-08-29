"""Модуль вьюсетов для работы с тегами, ингредиентами и рецептами."""

from django.shortcuts import get_object_or_404, redirect

from .models import Recipe


def recipe_short_link_redirect(request, pk):
    """Генерирует редирект на фронтенд-страницу рецепта."""
    recipe = get_object_or_404(Recipe, pk=pk)
    return redirect(recipe)
