# Student Project API

Минимальная основа REST API на **FastAPI** + **PostgreSQL** + **SQLAlchemy (async)** + **Alembic**.

## Стек технологий

| Компонент       | Библиотека                     |
|-----------------|-------------------------------|
| Фреймворк       | FastAPI 0.115                 |
| Валидация       | Pydantic v2                   |
| База данных      | PostgreSQL + asyncpg           |
| ORM             | SQLAlchemy 2.0 (async)        |
| Миграции        | Alembic                        |
| Аутентификация  | JWT (python-jose) + bcrypt    |
| Тесты           | pytest + pytest-asyncio       |

## Структура проекта

```
fastapi_project/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py       # /api/v1/auth/...
│   │       │   └── users.py      # /api/v1/users/...
│   │       └── router.py
│   ├── core/
│   │   ├── config.py             # Настройки (pydantic-settings)
│   │   └── security.py          # JWT + bcrypt
│   ├── db/
│   │   ├── base.py               # TimestampMixin
│   │   └── session.py            # AsyncSession, get_db()
│   ├── models/
│   │   └── user.py               # SQLAlchemy модель User
│   ├── schemas/
│   │   └── user.py               # Pydantic схемы
│   ├── services/
│   │   └── user_service.py       # Бизнес-логика
│   └── main.py                   # Точка входа FastAPI
├── migrations/                   # Alembic
├── tests/
│   └── test_health.py
├── .env.example
├── alembic.ini
├── pytest.ini
└── requirements.txt
```

## Быстрый старт

### 1. Клонирование и зависимости

```bash
# Создаём виртуальное окружение
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

### 2. Настройка окружения

```bash
cp .env.example .env
# Откройте .env и заполните POSTGRES_* поля своими данными
```

### 3. База данных

```bash
# Создаём БД в PostgreSQL (если ещё не создана)
psql -U postgres -c "CREATE DATABASE student_db;"

# Создаём первую миграцию и применяем её
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

### 4. Запуск

```bash
uvicorn app.main:app --reload
```

Откройте в браузере:
- **Swagger UI** → http://localhost:8000/docs
- **ReDoc**       → http://localhost:8000/redoc

## API Endpoints

### Аутентификация
| Метод | Путь                     | Описание              |
|-------|--------------------------|-----------------------|
| POST  | `/api/v1/auth/register`  | Регистрация           |
| POST  | `/api/v1/auth/login`     | Вход (получить токен) |

### Пользователи (требуют JWT)
| Метод  | Путь                   | Описание              |
|--------|------------------------|-----------------------|
| GET    | `/api/v1/users/me`     | Мой профиль           |
| PATCH  | `/api/v1/users/me`     | Обновить профиль      |
| DELETE | `/api/v1/users/me`     | Удалить аккаунт       |
| GET    | `/api/v1/users/{id}`   | Профиль пользователя  |
| GET    | `/api/v1/users/`       | Список пользователей  |

## Тесты

```bash
pytest -v
```

## Расширение проекта

Чтобы добавить новый ресурс (например, `Post`):

1. Создайте модель в `app/models/post.py`
2. Создайте схемы в `app/schemas/post.py`
3. Создайте сервис в `app/services/post_service.py`
4. Создайте роутер в `app/api/v1/endpoints/posts.py`
5. Зарегистрируйте роутер в `app/api/v1/router.py`
6. Создайте миграцию: `alembic revision --autogenerate -m "add posts"`
7. Примените: `alembic upgrade head`
