"""Клиент для работы с Northwind API (практика 7)"""
import requests
from typing import Optional, List, Dict, Any

BASE_URL = "http://127.0.0.1:8000"
API_KEY = "secret-api-key-123"


class ApiError(Exception):
    """Ошибка API с текстом из поля detail (RFC 9457)."""
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail
        super().__init__(f"[{status}] {detail}")


def _headers(role: Optional[str] = None, idem_key: Optional[str] = None) -> Dict[str, str]:
    h = {"x-api-key": API_KEY}
    if role:
        h["X-Role"] = role
    if idem_key:
        h["Idempotency-Key"] = idem_key
    return h


def _handle(resp: requests.Response):
    if resp.status_code >= 400:
        try:
            data = resp.json()
            detail = data.get("detail", resp.text)
        except Exception:
            detail = resp.text
        raise ApiError(resp.status_code, detail)
    return resp.json()


def get_products() -> List[Dict[str, Any]]:
    return _handle(requests.get(f"{BASE_URL}/products", headers=_headers()))


def get_customers() -> List[Dict[str, Any]]:
    return _handle(requests.get(f"{BASE_URL}/customers", headers=_headers()))


def get_employees() -> List[Dict[str, Any]]:
    return _handle(requests.get(f"{BASE_URL}/employees", headers=_headers()))


def get_orders(status: Optional[str] = None, customer_id: Optional[str] = None,
               employee_id: Optional[int] = None, date_from: Optional[str] = None,
               date_to: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {}
    if status: params["status"] = status
    if customer_id: params["customer_id"] = customer_id
    if employee_id: params["employee_id"] = employee_id
    if date_from: params["date_from"] = date_from
    if date_to: params["date_to"] = date_to
    return _handle(requests.get(f"{BASE_URL}/orders", headers=_headers(), params=params))


def get_order(order_id: int) -> Dict[str, Any]:
    return _handle(requests.get(f"{BASE_URL}/orders/{order_id}", headers=_headers()))


def create_order(customer_id: str, items: List[Dict[str, Any]],
                 idem_key: Optional[str] = None,
                 employee_id: Optional[int] = None,
                 order_date: Optional[str] = None) -> Dict[str, Any]:
    body = {"customer_id": customer_id, "items": items}
    if employee_id: body["employee_id"] = employee_id
    if order_date: body["order_date"] = order_date
    return _handle(requests.post(
        f"{BASE_URL}/orders",
        headers=_headers(role="manager", idem_key=idem_key),
        json=body,
    ))


def approve_order(order_id: int, approver_id: int, comment: str = "",
                  decision: str = "approved") -> Dict[str, Any]:
    body = {"approver_id": approver_id, "comment": comment, "decision": decision}
    return _handle(requests.post(
        f"{BASE_URL}/orders/{order_id}/approve",
        headers=_headers(role="boss"),
        json=body,
    ))


def get_report(date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {}
    if date_from: params["date_from"] = date_from
    if date_to: params["date_to"] = date_to
    return _handle(requests.get(
        f"{BASE_URL}/reports/orders",
        headers=_headers(role="boss"),
        params=params,
    ))


def get_notifications() -> List[Dict[str, Any]]:
    return _handle(requests.get(f"{BASE_URL}/notifications", headers=_headers()))
