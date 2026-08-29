"""Модуль описания моделей пользователей и подписок."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q


class User(AbstractUser):
    """Кастомная модель пользователя.

    Использует email в качестве
    основного поля для аутентификации и добавляет поле для аватара.
    """

    email = models.EmailField(
        'Адрес электронной почты',
        max_length=254,
        unique=True,
    )
    username = models.CharField(
        'Уникальный юзернейм',
        max_length=150,
        unique=True,
    )
    first_name = models.CharField(
        verbose_name='Имя',
        max_length=150,
    )
    last_name = models.CharField(
        'Фамилия',
        max_length=150,
    )
    avatar = models.ImageField(
        verbose_name='Аватар',
        upload_to='users/',
        null=True,
        blank=True,
    )

    # Используем email для входа.
    USERNAME_FIELD = 'email'
    # Обязательные поля при создании суперпользователя.
    REQUIRED_FIELDS = ('username', 'first_name', 'last_name')

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ('username',)

    def __str__(self):
        """Возвращает строковый вид пользователя."""
        return self.username


class Subscribe(models.Model):
    """Модель подписок пользователей.

    Реализует связь между подписчиком и автором,
    на которого оформлена подписка.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Подписчик'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscribers',
        verbose_name='Автор'
    )

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'author'),
                name='unique_subscription',
            ),
            models.CheckConstraint(
                condition=~Q(user=F('author')),
                name='prevent_self_subscription',
            ),
        ]

    def __str__(self):
        """Возвращает информацию о подписке в читаемом виде."""
        return f'{self.user} подписан на {self.author.username}'
