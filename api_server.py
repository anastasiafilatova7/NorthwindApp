from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

#загружаем переменные окружения (создадим файл .env позже)
load_dotenv()

app = FastAPI(title="Northwind API", version="1.0.0")

#настройки подключения к бд
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "NorthwindApp_Migrations", #база, которую мы создали миграциями
    "user": "postgres",
    "password": os.getenv("DB_PASSWORD", "12345") #пароль берем из .env
}

#модель ответа для продукта
class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    unit_price: Optional[float] = None
    units_in_stock: Optional[int] = None

#функция проверки API-ключа
API_KEY = os.getenv("API_KEY", "secret-api-key-123")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    return x_api_key

#endpoints
@app.get("/products", response_model=List[ProductResponse])
def get_products(api_key: str = Depends(verify_api_key)):
    """Получить список всех продуктов (требуется API-ключ)."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT product_id, product_name, unit_price, units_in_stock FROM products ORDER BY product_id LIMIT 20;")
        products = cur.fetchall()
        cur.close()
        conn.close()
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, api_key: str = Depends(verify_api_key)):
    """Получить продукт по ID."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT product_id, product_name, unit_price, units_in_stock FROM products WHERE product_id = %s;", (product_id,))
        product = cur.fetchone()
        cur.close()
        conn.close()
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

#обработчик ошибок в формате RFC 9457 (Problem Details)
#это требование из задания (Этап 1). FastAPI по умолчанию отдает {"detail": "..."}, а нам нужно строго по стандарту
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": "about:blank",
            "title": exc.detail,
            "status": exc.status_code,
            "detail": exc.detail
        },
        media_type="application/problem+json"
    )
