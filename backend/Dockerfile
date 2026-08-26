FROM python:3.12

WORKDIR /app

# Устанавливаем gunicorn
RUN pip install gunicorn==25.3.0

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install -r requirements.txt --no-cache-dir

# Копируем весь код проекта
COPY . .

# Выполняем миграции, собираем статику и запускаем Gunicorn для Foodgram
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --no-input && gunicorn --bind 0.0.0.0:8000 foodgram.wsgi:application"]