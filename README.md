Вижу, что при копировании немного сломалась разметка Markdown (пропали выделения кода, заголовки и съехали списки), плюс я подставил реальное название твоего репозитория из бейджика и твои настоящие контакты.

Я всё аккуратно починил! Вот финальный, **идеально отформатированный вариант**.

Просто скопируй этот блок (нажми кнопку копирования в правом верхнем углу) и вставь в свой файл `README.md`.

```markdown
# Проект Foodgram: Деплой и CI/CD

[![CI/CD Status](https://github.com/z1r0vin/foodgram-project-react/actions/workflows/main.yml/badge.svg)](https://github.com/z1r0vin/foodgram-project-react/actions)

## 📌 Описание

Этот проект представляет собой комплексное веб-решение — платформу **Foodgram** (продуктовый помощник и социальная сеть для обмена кулинарными рецептами).

**Какую задачу решает проект:**

* Организует изолированную многоконтейнерную инфраструктуру (backend, frontend, db, nginx) с использованием **Docker** и **Docker Compose**.
* Автоматизирует непрерывную интеграцию и развертывание (CI/CD) с помощью **GitHub Actions**.
* Обеспечивает безопасный доступ к приложению по протоколу HTTPS через системный **Nginx**, SSL-сертификаты Let's Encrypt и домен DuckDNS.
* Предоставляет пользователям функционал публикации рецептов, подписок на авторов и формирования списка покупок.

**Польза проекта:** Демонстрирует полноценный стек современной веб-разработки, обеспечивая отказоустойчивость бэкенда на Django/Gunicorn, фронтенда на React, реляционную базу данных PostgreSQL и автоматическую доставку кода на продакшен-сервер в Яндекс Облаке.

---

## ⚙️ Установка и запуск

### Системные требования

* Установленный **Git**
* **Docker** и **Docker Compose**

### Порядок развертывания локально

1. **Клонируйте репозиторий:**
```bash
git clone [https://github.com/z1r0vin/foodgram-project-react.git](https://github.com/z1r0vin/foodgram-project-react.git)
cd foodgram-project-react

```

2. **Настройте переменные окружения (`.env`):**
Создайте в корне проекта (или в папке `infra/`) файл `.env` со следующими параметрами:

```env
SECRET_KEY=ваш_длинный_секретный_ключ_django
DEBUG=False
ALLOWED_HOSTS=foodgramziro.duckdns.org,www.foodgramziro.duckdns.org,127.0.0.1,localhost
POSTGRES_DB=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=ваш_надежный_пароль
DB_HOST=db
DB_PORT=5432

```

3. **Запустите проект с помощью Docker Compose:**

```bash
sudo docker compose up -d --build

```

*(Если ваш файл называется иначе или лежит в другой папке, используйте флаг `-f infra/docker-compose.yml`)*

4. **Выполните миграции, соберите статику и загрузите ингредиенты:**

```bash
sudo docker compose exec backend python manage.py migrate
sudo docker compose exec backend python manage.py collectstatic --no-input
sudo docker compose exec backend python manage.py load_ingredients

```

5. **Создайте суперпользователя (администратора):**

```bash
sudo docker compose exec backend python manage.py createsuperuser

```

---

## 🔌 Примеры запросов к API

### 1. Получение списка рецептов (GET-запрос)

* **Запрос через терминал:**

```bash
curl -X GET [https://foodgramziro.duckdns.org/api/recipes/](https://foodgramziro.duckdns.org/api/recipes/)

```

* **Пример ответа сервера:**

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "tags": [
        {
          "id": 1,
          "name": "Завтрак",
          "color": "#E26C2D",
          "slug": "breakfast"
        }
      ],
      "author": {
        "email": "user@example.com",
        "id": 1,
        "username": "zirovin",
        "first_name": "Ziro",
        "last_name": "Vin"
      },
      "ingredients": [
        {
          "id": 1,
          "name": "Яйцо куриное",
          "measurement_unit": "шт.",
          "amount": 2
        }
      ],
      "name": "Яичница",
      "image": "[https://foodgramziro.duckdns.org/media/recipes/images/egg.jpg](https://foodgramziro.duckdns.org/media/recipes/images/egg.jpg)",
      "text": "Отличный быстрый завтрак.",
      "cooking_time": 10
    }
  ]
}

```

### 2. Получение токена авторизации (POST-запрос)

* **Запрос через терминал:**

```bash
curl -X POST [https://foodgramziro.duckdns.org/api/auth/token/login/](https://foodgramziro.duckdns.org/api/auth/token/login/) \
     -H "Content-Type: application/json" \
     -d '{"email": "user@example.com", "password": "your_password"}'

```

* **Пример ответа сервера:**

```json
{
  "auth_token": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0"
}

```

---

## 👨‍💻 Автор проекта

**Zirovinzzz (z1r0vin)**

*Backend-разработчик (Python, Django, Docker)*

* 🐙 **GitHub:** [https://github.com/z1r0vin](https://github.com/z1r0vin)
* 📧 **Email:** ilya.fox.07@inbox.ru
* ✈️ **Telegram:** [@Lisichkinwhbcg](https://www.google.com/search?q=https://t.me/Lisichkinwhbcg)

*Проект разработан в рамках изучения современных технологий деплоя, CI/CD и контейнеризации.*

```