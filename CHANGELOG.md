## [0.2.0] - 2026-12-28

### Added
- Эндпоинты `/orders` (GET, POST), `/orders/{id}` (GET), `/orders/{id}/approve` (POST), `/reports/orders` (GET), `/notifications` (GET), `/customers` (GET), `/employees` (GET).
- Поля `status`, `idempotency_key`, `approver_id`, `approval_comment` в `orders`; таблица `notifications` (миграция `974defa1845d`).
- Идемпотентность `POST /orders` по заголовку `Idempotency-Key`.
- Разграничение ролей через заголовок `X-Role`.
- Tkinter-интерфейс: вкладки «Заказы (API)», «Создать заказ (API)», «Уведомления (API)»; «Отчёт по заказам (API)», «Уведомления (API)».
- Обёртка API: `api_client.py`.
- Документация: `docs/module7/ui_spec.md`, `docs/module7/adr/004_interface_approach.md`, `docs/module7/automation/README.md`, `docs/module7/prototype/`.

# Журнал изменений

## [0.1.0] - 2026-11-03

### Добавлено
- Базовая структура оконного приложения на Python (Tkinter).
- Подключение к базе данных PostgreSQL (Northwind).
- Модуль авторизации с разграничением прав для 4 ролей.
- C4-диаграммы архитектуры (Level 1 и Level 2).
- ER-диаграмма базы данных.
- Файл архитектурных решений ADR 001.
- Документация в папке `docs/`.
- Настроен `.gitignore` и `requirements.txt`.
