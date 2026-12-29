# Зафиксированная версия базового образа
FROM python:3.13-slim

# Переменные окружения: не писать .pyc, не буферизовать stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Сначала только зависимости — для кэша сборки
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Потом остальной код
COPY . .

EXPOSE 8000

# Запуск: миграции + uvicorn
CMD ["sh", "-c", "alembic -c alembic.ini upgrade head && uvicorn api_server:app --host 0.0.0.0 --port 8000"]