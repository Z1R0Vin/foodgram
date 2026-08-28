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
        file_path = os.path.join(settings.BASE_DIR, '../data/ingredients.csv')

        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            ingredients = [
                Ingredient(
                    name=name,
                    measurement_unit=measurement_unit,
                )
                for name, measurement_unit in reader
            ]

            Ingredient.objects.bulk_create(ingredients)
        self.stdout.write(
            self.style.SUCCESS('Ингредиенты успешно загружены в базу!')
        )
