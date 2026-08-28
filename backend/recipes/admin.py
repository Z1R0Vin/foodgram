"""Модуль настройки панели администратора для рецептов, ингредиентов и tag."""

from django.contrib import admin

from .models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                     ShoppingCart, Tag)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Административная панель для управления тегами рецептов."""

    list_display = ('id', 'name', 'slug')
    search_fields = ('name', 'slug')


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    """Административная панель для справочника ингредиентов."""

    list_display = ('id', 'name', 'measurement_unit')
    # Префикс ^ задает поиск по началу строки (startswith),
    # что ускоряет поиск по большому списку продуктов.
    search_fields = ('^name',)


class RecipeIngredientInline(admin.TabularInline):
    """Инлайн-панель для добавления ингредиентов в форму рецепта."""

    model = RecipeIngredient
    # Количество пустых строк для ввода новых ингредиентов по умолчанию.
    extra = 1
    # Ограничение: нельзя сохранить рецепт, не указав хотя бы 1 ингредиент.
    min_num = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    """Административная панель для управления рецептами."""

    list_display = ('id', 'name', 'author', 'get_favorite_count')
    # Поиск по названию и через ForeignKey по имени пользователя.
    search_fields = ('name', 'author__username')
    list_filter = ('tags',)
    inlines = (RecipeIngredientInline,)

    @admin.display(description='В избранном')
    def get_favorite_count(self, recipe):
        """Возвращает общее количество добавлений рецепта в избранное."""
        return recipe.favorites.count()


class BaseUserRecipeAdmin(admin.ModelAdmin):
    """Базовый класс админ-панели для связей пользователя и рецепта."""
    list_display = ('id', 'user', 'recipe')


@admin.register(Favorite)
class FavoriteAdmin(BaseUserRecipeAdmin):
    """Админ-панель для управления избранными рецептами пользователей."""
    pass


@admin.register(ShoppingCart)
class ShoppingCartAdmin(BaseUserRecipeAdmin):
    """Админ-панель для управления списками покупок пользователей."""
    pass
