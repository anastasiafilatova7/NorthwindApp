# Коллекция тестов API (Bruno / Postman)

**Переменные окружения:**
- baseUrl: http://localhost:8000/api/v1
- apiKey: secret-key-123

---

## Группа 1: Успешные сценарии

### 1.1. Получить список клиентов (GET)
- Метод: GET
- URL: {{baseUrl}}/customers?limit=5
- Заголовки: X-API-Key: {{apiKey}}
- Ожидаемый результат: Код 200. Массив клиентов.

### 1.2. Создать клиента (POST)
- Метод: POST
- URL: {{baseUrl}}/customers
- Заголовки: X-API-Key: {{apiKey}}, Content-Type: application/json
- Тело запроса:
  {
    "customer_id": "TEST1",
    "company_name": "Тестовая компания",
    "contact_name": "Иван Иванов"
  }
- Ожидаемый результат: Код 201 (Создано).

### 1.3. Получить заказы (GET)
- Метод: GET
- URL: {{baseUrl}}/orders
- Заголовки: X-API-Key: {{apiKey}}
- Ожидаемый результат: Код 200. Массив заказов.

---

## Группа 2: Сценарии ошибок

### 2.1. Получить несуществующего клиента (404)
- Метод: GET
- URL: {{baseUrl}}/customers/UNKNOWN
- Заголовки: X-API-Key: {{apiKey}}
- Ожидаемый результат: Код 404. Ошибка в формате RFC 9457.

### 2.2. Создать клиента с неверными данными (400)
- Метод: POST
- URL: {{baseUrl}}/customers
- Заголовки: X-API-Key: {{apiKey}}, Content-Type: application/json
- Тело запроса:
  {
    "customer_id": 123,
    "company_name": ""
  }
- Ожидаемый результат: Код 400 (Bad Request) или 422 (Unprocessable Entity). Ошибка валидации.

---

## Группа 3: Проверка аутентификации и авторизации

### 3.1. Запрос без API-ключа (401)
- Метод: GET
- URL: {{baseUrl}}/customers
- Заголовки: (без X-API-Key)
- Ожидаемый результат: Код 401 (Unauthorized).

### 3.2. Запрос с неверным API-ключом (403)
- Метод: GET
- URL: {{baseUrl}}/customers
- Заголовки: X-API-Key: wrong-key
- Ожидаемый результат: Код 403 (Forbidden) или 401.
