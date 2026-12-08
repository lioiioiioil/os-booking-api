# Бронирование столика

Небольшой API на FastAPI для тестового задания ОСЬ.

## Запуск

Нужен Python 3.11 или новее. Команды для запуска из корня проекта.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app
```

Создать бронь и посмотреть список можно в [Swagger UI](http://127.0.0.1:8000/docs). Брони хранятся в файле `bookings.db` в текущей папке.
