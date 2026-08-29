"""Модуль сериализаторов для API пользователей и рецептов."""

import base64

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from djoser import serializers as djoser_serializers
from recipes.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                            ShoppingCart, Tag)
from rest_framework import serializers
from users.models import Subscribe

User = get_user_model()


class Base64ImageField(serializers.ImageField):
    """Кастомное поле для сериализации изображений в формате Base64."""

    def to_internal_value(self, base_data):
        if isinstance(base_data, str) and base_data.startswith('data:image'):
            format, imgstr = base_data.split(';base64,')
            ext = format.split('/')[-1]
            base_data = ContentFile(base64.b64decode(imgstr),
                                    name=f'temp.{ext}')
        return super().to_internal_value(base_data)


class UserCreateSerializer(djoser_serializers.UserCreateSerializer):
    """Сериализатор для регистрации пользователя."""

    class Meta(djoser_serializers.UserCreateSerializer.Meta):
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name', 'password'
        )


class UserSerializer(djoser_serializers.UserSerializer):
    """Сериализатор для отображения пользователя."""

    is_subscribed = serializers.SerializerMethodField()
    avatar = Base64ImageField(required=False)

    class Meta(djoser_serializers.UserSerializer.Meta):
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name',
            'is_subscribed', 'avatar'
        )

    def get_is_subscribed(self, author):
        request = self.context.get('request')
        return bool(
            request and request.user.is_authenticated
            and author.subscribers.filter(user=request.user).exists()
        )


class RecipeShortSerializer(serializers.ModelSerializer):
    """Короткий сериализатор рецепта для вложенных списков."""

    class Meta:
        model = Recipe
        fields = ('id', 'name', 'image', 'cooking_time')


class SubscribeSerializer(UserSerializer):
    """Сериализатор для списка подписок с рецептами автора."""

    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.IntegerField(
        source='recipes.count',
        read_only=True,
    )

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + (
            'recipes',
            'recipes_count',
        )

    def get_recipes(self, author):
        """Возвращает рецепты автора с учетом возможного лимита."""
        request = self.context.get('request')
        recipes_limit = request.GET.get('recipes_limit')
        recipes = author.recipes.all()
        if recipes_limit:
            try:
                recipes = recipes[:int(recipes_limit)]
            except ValueError:
                pass
        return RecipeShortSerializer(
            recipes,
            many=True,
            context={'request': request},
        ).data


class TagSerializer(serializers.ModelSerializer):
    """Сериализатор для тегов."""

    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор для ингредиентов."""

    class Meta:
        model = Ingredient
        fields = '__all__'


class RecipeIngredientReadSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения ингредиентов в рецепте."""

    id = serializers.IntegerField(
        source='ingredient.id',
        read_only=True,
    )
    name = serializers.CharField(
        source='ingredient.name',
        read_only=True,
    )
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit',
        read_only=True,
    )

    class Meta:
        model = RecipeIngredient
        fields = ('id', 'name', 'measurement_unit', 'amount')


class AddIngredientSerializer(serializers.Serializer):
    """Сериализатор для добавления ингредиента при создании рецепта."""

    id = serializers.PrimaryKeyRelatedField(
        queryset=Ingredient.objects.all(),
    )
    amount = serializers.IntegerField(min_value=1)


class RecipeBaseSerializer(serializers.ModelSerializer):
    """Базовый сериализатор для рецептов с общими полями."""

    image = Base64ImageField()
    author = UserSerializer(read_only=True)


class RecipeReadSerializer(RecipeBaseSerializer):
    """Полный сериализатор для чтения рецептов."""

    tags = TagSerializer(many=True, read_only=True)
    ingredients = RecipeIngredientReadSerializer(
        many=True,
        source='recipe_ingredients',
    )
    is_favorited = serializers.BooleanField(read_only=True, default=False)
    is_in_shopping_cart = serializers.BooleanField(read_only=True,
                                                   default=False)

    class Meta:
        model = Recipe
        fields = (
            'id',
            'tags',
            'author',
            'ingredients',
            'is_favorited',
            'is_in_shopping_cart',
            'name',
            'image',
            'text',
            'cooking_time',
        )


class RecipeCreateSerializer(RecipeBaseSerializer):
    """Сериализатор для создания и редактирования рецептов."""

    ingredients = AddIngredientSerializer(many=True)

    class Meta:
        model = Recipe
        fields = (
            'id',
            'tags',
            'author',
            'ingredients',
            'name',
            'image',
            'text',
            'cooking_time',
        )

    def create_ingredients(self, ingredients, recipe):
        """Создает связи рецепта с ингредиентами через bulk_create."""
        RecipeIngredient.objects.bulk_create(
            [
                RecipeIngredient(
                    ingredient=item.get('id'),
                    recipe=recipe,
                    amount=item.get('amount'),
                )
                for item in ingredients
            ]
        )

    def create(self, validated_data):
        """Сохраняет новый рецепт с тегами и ингредиентами."""
        data = validated_data.copy()
        tags = data.pop('tags')
        ingredients = data.pop('ingredients')
        data['author'] = self.context['request'].user
        recipe = super().create(data)
        recipe.tags.set(tags)
        self.create_ingredients(ingredients, recipe)
        return recipe

    def update(self, instance, validated_data):
        """Обновляет существующий рецепт."""
        data = validated_data.copy()

        tags = data.pop('tags', None)
        ingredients = data.pop('ingredients', None)

        if tags is not None:
            instance.tags.set(tags)
        if ingredients is not None:
            instance.ingredients.clear()
            self.create_ingredients(ingredients, instance)
        return super().update(instance, data)

    def to_representation(self, instance):
        """Возвращает данные рецепта через сериализатор чтения."""
        return RecipeReadSerializer(
            instance,
            context=self.context,
        ).data


class FavoriteSerializer(serializers.ModelSerializer):
    """Сериализатор для добавления в избранное."""

    class Meta:
        model = Favorite
        fields = ('user', 'recipe')
        validators = []

    def validate(self, data):
        user = data.get('user')
        recipe = data.get('recipe')

        if user.favorites.filter(recipe=recipe).exists():
            raise serializers.ValidationError(
                {'errors': 'Рецепт уже добавлен в избранное.'}
            )
        return data

    def to_representation(self, instance):
        return RecipeShortSerializer(
            instance.recipe,
            context=self.context
        ).data


class ShoppingCartSerializer(serializers.ModelSerializer):
    """Сериализатор для добавления в список покупок."""

    class Meta:
        model = ShoppingCart
        fields = ('user', 'recipe')
        validators = []

    def validate(self, data):
        user = data.get('user')
        recipe = data.get('recipe')

        if user.shopping_cart.filter(recipe=recipe).exists():
            raise serializers.ValidationError(
                {'errors': 'Рецепт уже добавлен в список покупок.'}
            )
        return data

    def to_representation(self, instance):
        return RecipeShortSerializer(
            instance.recipe,
            context=self.context
        ).data


class SubscriptionCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания подписки."""

    class Meta:
        model = Subscribe
        fields = ('user', 'author')
        validators = []

    def validate(self, data):
        user = data.get('user')
        author = data.get('author')

        if user == author:
            raise serializers.ValidationError(
                {'errors': 'Нельзя подписаться на себя!'}
            )
        if author.subscribers.filter(user=user).exists():
            raise serializers.ValidationError(
                {'errors': 'Вы уже подписаны на этого пользователя!'}
            )
        return data

    def to_representation(self, instance):
        return SubscribeSerializer(
            instance.author,
            context=self.context
        ).data
