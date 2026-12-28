# Автоматизация бизнес-процессов (практика 7)

## Автоматизированные процессы

### 1. Подача заявки (с идемпотентностью)

- **API**: `POST /orders` с заголовком `Idempotency-Key`.
- **Логика**: если ключ уже есть в `orders.idempotency_key` — возвращается существующий заказ (без дубликата).
- **Проверка**: повторный `POST` с `Idempotency-Key: test-1` вернул тот же `order_id: 1`.
- **Скриншоты**: `01_create_order/01_create_order.png`, `02_no_duplicate/02_no_duplicate.png`.

### 2. Согласование по маршруту

- **API**: `POST /orders/{order_id}/approve` (роль `boss`/`manager`).
- **Логика**: смена статуса `new → approved/rejected`, запись `approver_id` и `approval_comment`.
- **Проверка**: `POST /orders/1/approve` с `decision: approved` → `status: approved`, `approver_id: 2`.
- **Скриншоты**: `03_approve/03_approve.png`.

### 3. Уведомление о смене статуса

- **API**: при `approve` создаётся запись в `notifications` (recipient_role `manager`).
- **Логика**: уведомление не создаётся, если операция отклонена (4xx/5xx).
- **Проверка**: `GET /notifications` вернул 2 записи с `message: "Заказ №1 approved. Комментарий: Согласовано"`.
- **Скриншоты**: `04_notification/04_notification.png`, `ui/ui_notifications_manager.png`, `ui/ui_notifications_boss.png`.

### 4. Отчёт по заказам за период

- **API**: `GET /reports/orders?date_from=...&date_to=...` (роль `boss`).
- **Логика**: агрегация `SUM(unit_price * quantity * (1 - discount))`.
- **Проверка**: заказ №1, `total: 36.0`.
- **Скриншоты**: `05_report/05_report.png`, `ui/ui_report.png`.

### 5. Маршрутизация задач (назначение исполнителя)

- **API**: `employee_id` в `orders` (или `PATCH /orders/{id}/status`).
- **Логика**: назначение исполнителя по территории/нагрузке (`employee_territories`, `orders.employee_id`).
- **Проверка**: в карточке заказа отображается `employee_id`.

## Сквозной сценарий (проверен)

1. Вход `manager` → форма создания заказа → `customer_id: ALFKI`, товар `1`, кол-во `2`, цена `18.0`, `Idempotency-Key: test-1` → заказ №1 создан, статус `new`.
2. Повторная подача с тем же ключом → тот же `order_id: 1` (без дубликата).
3. Вход `boss` → `POST /orders/1/approve` (`decision: approved`, `approver_id: 2`, комментарий «Согласовано») → статус `approved`.
4. `GET /notifications` → 2 записи для `manager`.
5. `GET /reports/orders?date_from=2026-01-01&date_to=2026-12-31` → заказ №1, `total: 36.0`.

## Соответствие предыдущим модулям

- Идемпотентность (работа №6) — повторная подача не создаёт дубликат.
- Уведомления не отправляются при отказе операции.
- Разграничение прав: аутентификация (`x-api-key`) отделена от авторизации (`X-Role`).