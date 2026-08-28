"""Модуль вьюсетов для работы с тегами, ингредиентами и рецептами."""

from django.shortcuts import get_object_or_404, redirect

from .models import Recipe


def recipe_short_link_redirect(request, pk):
    """Для перенаправление которкой ссылки"""
    recipe = get_object_or_404(Recipe, pk=pk)
    return redirect(f'/recipes/{recipe.pk}/')
