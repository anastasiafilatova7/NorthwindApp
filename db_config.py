import os
import psycopg2
from psycopg2 import sql

#параметры подключения
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "NorthwindApp_Migrations"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "12345"),
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG) #возвращает соединение с базой данных
