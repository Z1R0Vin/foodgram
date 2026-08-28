"""Модуль тегов для проверки API рецептов."""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from recipes.models import Ingredient, Recipe, Tag

User = get_user_model()


class FoodgramAPITests(APITestCase):
    """Тест-кейс для проверки эндпоинтов API."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='test_user',
            email='test@example.com',
            password='testpassword123',
            first_name='Тест',
            last_name='Тестов',
        )

        cls.tag = Tag.objects.create(
            name='Завтрак',
            slug='breakfast',
        )

        cls.ingredient = Ingredient.objects.create(
            name='Яйцо',
            measurement_unit='шт',
        )

    def setUp(self):
        self.guest_client = self.client

        self.authorized_client = self.client.__class__()
        self.authorized_client.force_authenticate(user=self.user)

    def test_tags_list_public(self):
        """Проверка, что список тегов доступен любому пользователю."""
        response = self.guest_client.get('/api/tags/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['name'], self.tag.name)

    def test_ingredients_list_public(self):
        """Проверка, что список ингредиентов доступен без токена."""
        response = self.guest_client.get('/api/ingredients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['name'], self.ingredient.name)

    def test_recipes_list_public(self):
        """Проверка, что список рецептов доступен без авторизации."""
        response = self.guest_client.get('/api/recipes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_recipe_guest_denied(self):
        """Анонимный пользователь не может создать рецепт."""
        data = {
            'name': 'Яичница',
            'text': 'Жарим яйца.',
            'cooking_time': 10,
            'tags': [self.tag.id],
            'ingredients': [
                {'id': self.ingredient.id, 'amount': 2}
            ],
        }
        response = self.guest_client.post('/api/recipes/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_recipe_authorized(self):
        """Авторизованный пользователь может создать рецепт."""
        data = {
            'name': 'Вкусный завтрак',
            'text': 'Описание процесса готовки.',
            'cooking_time': 15,
            'tags': [self.tag.id],
            'ingredients': [
                {'id': self.ingredient.id, 'amount': 3}
            ],
            'image': (
                'data:image/png;base64,'
                'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAf'
                'FcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAA'
                'AABJRU5ErkJggg=='
            ),
        }
        response = self.authorized_client.post(
            '/api/recipes/',
            data,
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Recipe.objects.filter(name='Вкусный завтрак').exists(),
        )
