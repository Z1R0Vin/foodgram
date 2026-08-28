"""Модуль описания моделей для работы с рецептами, ингредиентами и тегами."""

from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import BooleanField, Exists, OuterRef, Value

User = get_user_model()


class RecipeQuerySet(models.QuerySet):
    """Кастомный QuerySet для модели Recipe."""

    def with_user_annotations(self, user):
        """Добавляет аннотации избранного и корзины покупок."""
        if user.is_authenticated:
            return self.annotate(
                is_favorited=Exists(
                    user.favorites.filter(recipe=OuterRef('pk'))
                ),
                is_in_shopping_cart=Exists(
                    user.shopping_cart.filter(recipe=OuterRef('pk'))
                )
            )
        return self.annotate(
            is_favorited=Value(False, output_field=BooleanField()),
            is_in_shopping_cart=Value(False, output_field=BooleanField())
        )


class NameModel(models.Model):
    """Абстрактная модель для добавления поля названия."""

    name = models.CharField(
        'Название',
        max_length=200,
    )

    class Meta:
        abstract = True


class Tag(models.Model):
    """Модель тегов для категоризации рецептов."""

    name = models.CharField(
        'Название',
        max_length=32,
        unique=True,
    )
    slug = models.SlugField(
        'Уникальный слаг',
        max_length=32,
        unique=True,
    )

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        """Возвращает строковое название тега."""
        return self.name


class Ingredient(NameModel):
    """Модель ингредиентов, используемых в рецептах."""

    measurement_unit = models.CharField(
        'Единица измерения',
        max_length=200,
    )

    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'

    def __str__(self):
        """Возвращает название ингредиента и единицу измерения."""
        return f'{self.name}, {self.measurement_unit}'


class Recipe(NameModel):
    """Модель рецепта блюда."""

    objects = RecipeQuerySet.as_manager()
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recipes',
        verbose_name='Автор',
    )
    image = models.ImageField(
        'Изображение',
        upload_to='recipes/images/',
    )
    text = models.TextField(
        'Описание',
    )
    ingredients = models.ManyToManyField(
        Ingredient,
        through='RecipeIngredient',
        related_name='recipes',
        verbose_name='Ингредиенты',
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='recipes',
        verbose_name='Теги',
    )
    cooking_time = models.PositiveSmallIntegerField(
        'Время приготовления',
        validators=[MinValueValidator(1)],
    )
    pub_date = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )

    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ('-pub_date',)

    def __str__(self):
        """Возвращает название рецепта."""
        return self.name


class RecipeIngredient(models.Model):
    """Промежуточная модель для связи рецептов и ингредиентов."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='recipe_ingredients',
        verbose_name='Рецепт',
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        verbose_name='Ингредиент',
    )
    amount = models.PositiveSmallIntegerField(
        'Количество',
        validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = 'Ингредиент в рецепте'
        verbose_name_plural = 'Ингредиенты в рецептах'
        constraints = [
            models.UniqueConstraint(
                fields=('recipe', 'ingredient'),
                name='unique_recipe_ingredient',
            )
        ]

    def __str__(self):
        """Возвращает информацию об ингредиенте в рецепте и его количестве."""
        return f'{self.ingredient.name} - {self.amount}'


class BaseUserRecipeRelation(models.Model):
    """Базовая абстрактная модель для связей пользователя и рецепта."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        verbose_name='Рецепт',
    )

    class Meta:
        abstract = True


class Favorite(BaseUserRecipeRelation):
    """Модель избранных рецептов."""

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        default_related_name = 'favorites'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='unique_favorite',
            )
        ]


class ShoppingCart(BaseUserRecipeRelation):
    """Модель списка покупок."""

    class Meta:
        verbose_name = 'Корзина покупок'
        verbose_name_plural = 'Корзина покупок'
        default_related_name = 'shopping_cart'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='unique_shopping_cart',
            )
        ]
