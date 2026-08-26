"""Кастомная команда Django для импорта ингредиентов из CSV-файла."""

import csv
import os

from django.conf import settings
from django.core.management.base import BaseCommand
from recipes.models import Ingredient


class Command(BaseCommand):
    """Загружает список ингредиентов из CSV-файла в базу данных."""

    help = 'Загружает данные об ингредиентах из CSV-файла'

    def handle(self, *args, **options):
        """Основная логика выполнения команды импорта."""
        # Указываем путь к файлу ingredients.csv
        file_path = os.path.join(settings.BASE_DIR, '../data/ingredients.csv')

        # Открываем файл для чтения с явным указанием кодировки UTF-8.
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            ingredients = []
            for row in reader:
                # row[0] - это название, row[1] - единица измерения
                ingredients.append(Ingredient(name=row[0],
                                              measurement_unit=row[1]))

            # Заносим весь список в базу данных за один раз
            Ingredient.objects.bulk_create(ingredients)
        self.stdout.write(self.style.SUCCESS
                          ('Ингредиенты успешно загружены в базу!'))
