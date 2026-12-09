# Бронирование столика

API бронирования столиков на FastAPI и SQLite. Тестовое задание ОСЬ.

## Запуск

Нужен Python 3.11 или новее. Команды для запуска из корня проекта.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app
```

В [Swagger UI](http://127.0.0.1:8000/docs) можно создать бронь, найти её по номеру и отменить. Список броней можно отфильтровать по дате через `GET /bookings?date=YYYY-MM-DD`.

## Тесты

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Как устроено

SQLite хранит брони в файле `bookings.db`, поэтому они сохраняются после перезапуска. Уникальный индекс по дате и времени исключает две активные брони на один слот. При конфликте API возвращает `409`. Отмена сохраняет запись со статусом `cancelled` и освобождает слот.

Схема создаётся при первом запуске. Миграции схемы пока не предусмотрены.
