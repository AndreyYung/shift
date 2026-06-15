# сервис бронирования переговорных комнат

## Стек технологий

- **Python 3.11+**
- **FastAPI** — веб-фреймворк
- **SQLAlchemy 2.0 (async)** — ORM, работа с PostgreSQL
- **PostgreSQL** — основное хранилище данных
- **JWT (python-jose)** — аутентификация
- **Poetry** — управление зависимостями
- **pytest / pytest-asyncio / httpx** — юнит- и интеграционные тесты
- **Docker / docker-compose** — контейнеризация


## 1 - Запуск локально (через Poetry)

1. Установите зависимости:

```bash
poetry install
```

2. Скопируйте файл с переменными окружения:

```bash
cp .env.example .env
```

По умолчанию `.env` настроен на подключение к PostgreSQL на `localhost:5432`.
Поднять базу можно отдельно через Docker:

```bash
docker ps
```

3. Запустите приложение:

```bash
poetry run uvicorn app.main:app --reload
```

или

```bash
poetry shell
uvicorn app.main:app --reload
```
`http://localhost:8000/docs`.



## 2 - Запуск через Docker
## 2.1 - запуск приложения через Docker ( сразу бд + приложение ( docker run))
```bash сеть докер
docker network create booking-net
```

```bash БД
docker run -d --name booking-db --network booking-net -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=booking -p 5432:5432 postgres:16-alpine
```
```bash Приложение
docker run -d --name booking-app --network booking-net -p 8000:8000 -e DATABASE_URL=postgresql+asyncpg://postgres:postgres@booking-db:5432/booking -e SECRET_KEY=your-secret-key booking-service
```
```bash 
docker ps
```
`http://localhost:8000/docs`.

### 2.2 - Сервис + PostgreSQL (docker-compose)

```bash
docker-compose up --build
```
`http://localhost:8000/docs`.
Сервис поднимется на `http://localhost:8000`, PostgreSQL — на порту `5432`.





## Запуск тестов

```bash
poetry install --with dev
poetry run pytest
```

С покрытием:

```bash
poetry run pytest --cov=app --cov-report=term-missing
```


## Аутентификация

Аутентификация — через JWT. Токен выдаётся по логину/паролю и имеет ограниченный срок действия 

### Регистрация

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "Andrey",
    "email": "Andrey@example.com",
    "password": "andrey123",
    "role": "employee"
  }'
```

Роли: `employee` (по умолчанию) или `admin`.

### Получение токена

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=andrey&password=andrey123"
```

Ответ:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```


## Примеры использования API

### 1. Создание комнаты (только администратор)

```bash
curl -X POST http://localhost:8000/api/v1/rooms/ \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Переговорка №1", "description": "На 1 этаже", "capacity": 6}'
```

### 2. Добавление временного слота к комнате (только администратор)

```bash
curl -X POST http://localhost:8000/api/v1/rooms/1/slots \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{"start_time": "09:00:00", "end_time": "11:00:00"}'
```

### 3. Список комнат со слотами

```bash
curl http://localhost:8000/api/v1/rooms/ \
  -H "Authorization: Bearer <token>"
```

### 4. Проверка доступности всех комнат на дату

```bash
curl "http://localhost:8000/api/v1/bookings/availability?booking_date=2025-12-25" \
  -H "Authorization: Bearer <token>"
```

Ответ:

```json
[
  {
    "room_id": 1,
    "room_name": "Переговорка №1",
    "date": "2025-12-25",
    "slots": [
      {"slot_id": 1, "start_time": "09:00:00", "end_time": "11:00:00", "is_available": true},
      {"slot_id": 2, "start_time": "13:00:00", "end_time": "16:00:00", "is_available": false}
    ]
  }
]
```

### 5. Создание бронирования

```bash
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"slot_id": 1, "booking_date": "2025-12-25"}'
```

### 6. Просмотр своих бронирований

```bash
curl http://localhost:8000/api/v1/bookings/my \
  -H "Authorization: Bearer <token>"
```

### 7. Отмена бронирования

```bash
curl -X DELETE http://localhost:8000/api/v1/bookings/1 \
  -H "Authorization: Bearer <token>"
```

- Сотрудник может отменить только своё бронирование (иначе — `403 Forbidden`).
- Администратор может отменить любое бронирование.

### 8. Просмотр всех бронирований (только администратор)

```bash
curl http://localhost:8000/api/v1/bookings/ \
  -H "Authorization: Bearer <admin_token>"
```
## Структура проекта

```
booking_service/
├── app/
│   ├── api/dev/          # роутеры (auth, rooms, bookings) и зависимости
│   ├── core/            # конфигурация, security (JWT, хеширование), исключения
│   ├── db/              # подключение к БД, базовый класс моделей
│   ├── models/          # SQLAlchemy ORM-модели
│   ├── schemas/         # Pydantic-схемы (DTO)
│   ├── services/        # бизнес-логика (слой сервисов)
│   └── main.py          # точка входа FastAPI
├── tests/
│   ├── unit/            # юнит-тесты (security, schemas)
│   └── integration/     # интеграционные тесты (HTTP API, SQLite in-memory)
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Права доступа

Сотрудник : просматривать доступность комнат, создавать свои бронирования, просматривать свои бронирования и отменять свои бронирования

Администратор имеет все возможности сотрудника + : отменять любые бронирования, просматривать все бронирования и создавать комнаты и временные слоты



## Примечания по разработке

-
