from fastapi import FastAPI, HTTPException, Header, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from datetime import date

load_dotenv()

app = FastAPI(title="Northwind API", version="1.0.0")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "NorthwindApp_Migrations"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "12345"),
}

API_KEY = os.getenv("API_KEY", "secret-api-key-123")


def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return x_api_key


def verify_role(allowed_roles: List[str]):
    def _check(x_role: str = Header(...)):
        if x_role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Role '{x_role}' is not allowed for this operation",
            )
        return x_role
    return _check


class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    unit_price: Optional[float] = None
    units_in_stock: Optional[int] = None


class OrderCreate(BaseModel):
    customer_id: str
    order_date: Optional[str] = None
    employee_id: Optional[int] = None
    items: List[dict] = []


class OrderResponse(BaseModel):
    order_id: int
    customer_id: Optional[str]
    employee_id: Optional[int]
    order_date: Optional[str]
    status: Optional[str]
    idempotency_key: Optional[str]
    approver_id: Optional[int]
    approval_comment: Optional[str]


class ApproveRequest(BaseModel):
    approver_id: int
    comment: Optional[str] = None
    decision: str = "approved"


@app.get("/products", response_model=List[ProductResponse])
def get_products(api_key: str = Depends(verify_api_key)):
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


@app.get("/orders", response_model=List[OrderResponse])
def get_orders(
    status: Optional[str] = Query(None),
    customer_id: Optional[str] = Query(None),
    employee_id: Optional[int] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    api_key: str = Depends(verify_api_key),
):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        sql = """
            SELECT order_id, customer_id, employee_id, order_date, status,
                   idempotency_key, approver_id, approval_comment
            FROM orders WHERE 1=1
        """
        params = []
        if status:
            sql += " AND status = %s"
            params.append(status)
        if customer_id:
            sql += " AND customer_id = %s"
            params.append(customer_id)
        if employee_id:
            sql += " AND employee_id = %s"
            params.append(employee_id)
        if date_from:
            sql += " AND order_date >= %s"
            params.append(date_from)
        if date_to:
            sql += " AND order_date <= %s"
            params.append(date_to)
        sql += " ORDER BY order_id DESC LIMIT 100"
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for r in rows:
            if r.get("order_date"):
                r["order_date"] = str(r["order_date"])
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.post("/orders", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    api_key: str = Depends(verify_api_key),
    x_role: str = Depends(verify_role(["manager", "boss"])),
    idempotency_key: Optional[str] = Header(None),
):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)

        if idempotency_key:
            cur.execute("SELECT order_id, customer_id, employee_id, order_date, status, idempotency_key, approver_id, approval_comment FROM orders WHERE idempotency_key = %s", (idempotency_key,))
            existing = cur.fetchone()
            if existing:
                cur.close()
                conn.close()
                existing["order_date"] = str(existing["order_date"]) if existing.get("order_date") else None
                return existing

        cur.execute("SELECT COALESCE(MAX(order_id), 0) + 1 AS new_id FROM orders")
        new_id = cur.fetchone()["new_id"]

        cur.execute(
            """INSERT INTO orders (order_id, customer_id, employee_id, order_date, status, idempotency_key)
               VALUES (%s, %s, %s, %s, 'new', %s)
               RETURNING order_id, customer_id, employee_id, order_date, status, idempotency_key, approver_id, approval_comment""",
            (new_id, order.customer_id, order.employee_id, order.order_date or date.today(), idempotency_key),
        )
        created = cur.fetchone()

        for item in order.items:
            cur.execute(
                """INSERT INTO order_details (order_id, product_id, unit_price, quantity, discount)
                   VALUES (%s, %s, %s, %s, %s)""",
                (new_id, item["product_id"], item.get("unit_price", 0), item.get("quantity", 1), item.get("discount", 0)),
            )

        conn.commit()
        cur.close()
        conn.close()
        created["order_date"] = str(created["order_date"]) if created.get("order_date") else None
        return created
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, api_key: str = Depends(verify_api_key)):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""SELECT order_id, customer_id, employee_id, order_date, status,
                              idempotency_key, approver_id, approval_comment
                       FROM orders WHERE order_id = %s""", (order_id,))
        order = cur.fetchone()
        if not order:
            cur.close()
            conn.close()
            raise HTTPException(status_code=404, detail="Order not found")
        cur.close()
        conn.close()
        order["order_date"] = str(order["order_date"]) if order.get("order_date") else None
        return order
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.post("/orders/{order_id}/approve", response_model=OrderResponse)
def approve_order(
    order_id: int,
    req: ApproveRequest,
    api_key: str = Depends(verify_api_key),
    x_role: str = Depends(verify_role(["boss", "manager"])),
):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT order_id FROM orders WHERE order_id = %s", (order_id,))
        if not cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(status_code=404, detail="Order not found")

        new_status = "approved" if req.decision == "approved" else "rejected"
        cur.execute(
            """UPDATE orders SET status = %s, approver_id = %s, approval_comment = %s
               WHERE order_id = %s
               RETURNING order_id, customer_id, employee_id, order_date, status, idempotency_key, approver_id, approval_comment""",
            (new_status, req.approver_id, req.comment, order_id),
        )
        updated = cur.fetchone()

        cur.execute(
            """INSERT INTO notifications (order_id, recipient_role, message, status)
               VALUES (%s, %s, %s, 'unread')""",
            (order_id, "manager", f"Заказ №{order_id} {new_status}. Комментарий: {req.comment or '-'}"),
        )

        conn.commit()
        cur.close()
        conn.close()
        updated["order_date"] = str(updated["order_date"]) if updated.get("order_date") else None
        return updated
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/reports/orders")
def get_report(
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    api_key: str = Depends(verify_api_key),
    x_role: str = Depends(verify_role(["boss", "manager"])),
):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        sql = """
            SELECT o.order_id, o.customer_id, o.order_date, o.status,
                   COALESCE(SUM(od.unit_price * od.quantity * (1 - od.discount)), 0) AS total
            FROM orders o
            LEFT JOIN order_details od ON o.order_id = od.order_id
            WHERE 1=1
        """
        params = []
        if date_from:
            sql += " AND o.order_date >= %s"
            params.append(date_from)
        if date_to:
            sql += " AND o.order_date <= %s"
            params.append(date_to)
        sql += " GROUP BY o.order_id, o.customer_id, o.order_date, o.status ORDER BY o.order_date DESC LIMIT 100"
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for r in rows:
            if r.get("order_date"):
                r["order_date"] = str(r["order_date"])
            r["total"] = float(r["total"])
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/notifications")
def get_notifications(api_key: str = Depends(verify_api_key)):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM notifications ORDER BY created_at DESC LIMIT 50")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for r in rows:
            r["created_at"] = str(r["created_at"]) if r.get("created_at") else None
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/customers")
def get_customers(api_key: str = Depends(verify_api_key)):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT customer_id, company_name, contact_name, city, country FROM customers ORDER BY customer_id LIMIT 100")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/employees")
def get_employees(api_key: str = Depends(verify_api_key)):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT employee_id, last_name, first_name, title FROM employees ORDER BY employee_id")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": "about:blank",
            "title": exc.detail,
            "status": exc.status_code,
            "detail": exc.detail,
        },
        media_type="application/problem+json",
    )
