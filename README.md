# TaskTracker API (FastAPI)

Репозиторий: **NozhkinVladislav_HW11_TaskTracker**

Учебный проект: веб‑сервис “Трекер задач” на **FastAPI** с **PostgreSQL**, **SQLAlchemy**, **Alembic**, **JWT‑аутентификацией**, аналитикой (**pandas**) и визуализацией (**matplotlib**), плюс автотесты (**pytest**).

---

## Стек

- Python 3.13+
- FastAPI, Uvicorn
- PostgreSQL
- SQLAlchemy 2.x (async)
- Alembic (миграции)
- JWT (python-jose)
- Hash паролей: passlib + argon2
- Аналитика: pandas
- Визуализация: matplotlib
- Тесты: pytest + pytest-asyncio + httpx

---

## Структура проекта

```
app/
  core/        # конфиги
  db/          # подключение к БД, сессии
  models/      # SQLAlchemy модели
  schemas/     # Pydantic схемы
  routers/     # FastAPI роутеры (API)
  services/    # бизнес‑логика (CRUD/аналитика/auth)
tests/         # автотесты
alembic/       # миграции
```

---

## Быстрый старт (dev)

### 1) Виртуальное окружение и зависимости

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Переменные окружения

Скопируй пример и заполни значения:

```bash
cp .env.example .env
```

Минимально нужно:
- `DATABASE_URL`
- `JWT_SECRET_KEY`

Пример `DATABASE_URL` для локального Postgres:
`postgresql+asyncpg://postgres:postgres@localhost:5432/tasktracker`

### 3) Поднять PostgreSQL (Docker)

```bash
docker compose up -d
```

Проверка:
```bash
docker compose ps
```

### 4) Применить миграции Alembic

```bash
alembic upgrade head
```

### 5) Запуск приложения

```bash
uvicorn app.main:app --reload
```

Swagger UI:
- http://127.0.0.1:8000/docs

Healthcheck:
- GET http://127.0.0.1:8000/health

---

## Аутентификация (JWT)

### Регистрация

`POST /auth/register` (JSON)

Пример:
```json
{
  "email": "user@example.com",
  "password": "secret123"
}
```

### Логин (получение токена)

`POST /auth/token` (**x-www-form-urlencoded / form-data**)

Поля:
- `username` (это email)
- `password`

Пример curl:
```bash
curl -X POST "http://127.0.0.1:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=secret123"
```

Ответ:
```json
{ "access_token": "...", "token_type": "bearer" }
```

### Как использовать токен

Передавай заголовок:
```
Authorization: Bearer <access_token>
```

В Swagger: нажми **Authorize** и вставь `Bearer <token>`.

---

## Задачи (CRUD + фильтры + статус)

Все эндпоинты задач требуют авторизацию (Bearer token).

- `POST /tasks` — создать задачу
- `GET /tasks` — список задач (фильтры)
- `GET /tasks/{task_id}` — получить задачу
- `PATCH /tasks/{task_id}` — частичное обновление
- `PATCH /tasks/{task_id}/status` — смена статуса
- `DELETE /tasks/{task_id}` — удалить

### Статусы
- `new`
- `in_progress`
- `done`
- `canceled`

### Фильтрация списка задач

`GET /tasks` поддерживает параметры:
- `status` — фильтр по статусу
- `q` — поиск по title (безопасный ILIKE с экранированием спецсимволов)
- `due_from`, `due_to` — диапазон due_date
- `limit`, `offset` — пагинация

---

## Аналитика и визуализация

Требуют авторизацию.

- `GET /analytics/summary` — JSON‑сводка по задачам текущего пользователя (pandas)
- `GET /analytics/status-plot.png` — PNG‑график распределения задач по статусам (matplotlib)

---

## Тесты

```bash
pytest
```

Тесты используют SQLite in-memory (через aiosqlite) и подменяют зависимость `get_session`,
поэтому не требуют поднятого Postgres для прогона.

---

## Безопасность (кратко)

- Пароли хранятся только в виде **хеша** (argon2).
- Доступ к задачам ограничен текущим пользователем (`current_user.id`).
- SQL-инъекции предотвращаются за счёт ORM и параметризации запросов; поиск `q` экранирует спецсимволы LIKE.

