# Контрольная работа №4 — FastAPI

## Структура проекта

```
cr4/
├── task9_alembic/      # Задание 9.1 — миграции Alembic
├── task10_errors/      # Задания 10.1 и 10.2 — обработка ошибок
├── task11_tests/       # Задания 11.1 и 11.2 — юнит-тесты
├── requirements.txt
└── .env.example
```

## Установка зависимостей

```bash
pip install -r requirements.txt
```

---

## Задание 9.1 — Alembic миграции

```bash
cd task9_alembic

# Миграция 1: создать таблицу products (id, title, price, count)
alembic upgrade 001

# Добавить 2 записи
python seed.py 1

# Миграция 2: добавить поле description (NOT NULL)
alembic upgrade 002

# Проверить, что description добавлен к существующим записям
python seed.py 2

# Запуск API
uvicorn app.main:app --reload
```

API доступен на http://localhost:8000 — документация: http://localhost:8000/docs

---

## Задание 10.1 — Кастомная обработка ошибок

```bash
cd task10_errors
uvicorn main_10_1:app --reload --port 8001
```

Проверка:
```bash
# 200 OK
curl http://localhost:8001/items/1

# 404 — ItemNotFoundError
curl http://localhost:8001/items/999

# 409 — InsufficientStockError (у товара id=2 stock=0)
curl -X POST "http://localhost:8001/items/2/buy?quantity=1"
```

---

## Задание 10.2 — Валидация данных

```bash
cd task10_errors
uvicorn main_10_2:app --reload --port 8002
```

Проверка:
```bash
# 201 — успешная регистрация
curl -X POST http://localhost:8002/users \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","age":25,"email":"alice@example.com","password":"secret123"}'

# 422 — возраст <= 18
curl -X POST http://localhost:8002/users \
  -H "Content-Type: application/json" \
  -d '{"username":"bob","age":16,"email":"bob@example.com","password":"secret123"}'
```

---

## Задание 11.1 и 11.2 — Юнит-тесты

```bash
cd task11_tests
pytest tests/ -v
```

**Результат:** 18 тестов, все `passed`

- `test_11_1_sync.py` — синхронные тесты (TestClient, pytest)
- `test_11_2_async.py` — асинхронные тесты (httpx.AsyncClient + ASGITransport + Faker)
