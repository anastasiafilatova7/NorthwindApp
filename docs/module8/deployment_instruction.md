# Инструкция по запуску контейнеризованного NorthwindApp

## Требования
- Docker Desktop (или Docker Engine + Docker Compose)
- Git

## Переменные окружения
Скопируйте `.env.example` в `.env` и при необходимости измените значения:

| Переменная | Назначение | Пример |
|---|---|---|
| POSTGRES_USER | Пользователь PostgreSQL | postgres |
| POSTGRES_PASSWORD | Пароль PostgreSQL | change_me |
| POSTGRES_DB | Имя базы данных | NorthwindApp_Migrations |
| APP_PORT | Порт приложения на хосте | 8000 |
| API_KEY | Ключ API (заголовок x-api-key) | change_me_api_key |
| DB_PASSWORD | Пароль для подключения приложения к БД | change_me |

## Запуск
```bash
cp .env.example .env
# отредактируйте .env при необходимости
docker compose up --build -d
```

## Проверка работоспособности
```bash
# Список заказов (должен вернуться JSON-массив)
curl -H "x-api-key: <ваш API_KEY>" http://127.0.0.1:8000/orders

# Swagger UI
# откройте в браузере http://127.0.0.1:8000/docs
```

## Создание заказа (проверка сквозного сценария)
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "x-api-key: <ваш API_KEY>" \
  -H "X-Role: manager" \
  -H "Idempotency-Key: test-1" \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"ALFKI","items":[{"product_id":1,"quantity":2,"unit_price":18.0,"discount":0}]}'
```

## Остановка
```bash
docker compose down
```

## Сохранность данных
Данные PostgreSQL хранятся в именованном томе `postgres_data`. При `docker compose restart` или `docker compose down` (без `-v`) данные сохраняются. Для удаления тома и данных используйте `docker compose down -v`.

## Пересборка после изменения зависимостей
```bash
docker compose up --build -d
```