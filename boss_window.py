"""Модуль интерфейса для роли Начальник (отчёты) — практика 7"""
import tkinter as tk
from tkinter import ttk, messagebox
from db_config import get_connection
import api_client


def open_boss_window():
    root = tk.Tk()
    root.title("Начальник - Отчеты Northwind")
    root.geometry("900x600")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    #Отчёт по заказам (API)
    rep_frame = ttk.Frame(notebook)
    notebook.add(rep_frame, text="Отчёт по заказам (API)")

    frm = ttk.Frame(rep_frame)
    frm.pack(fill="x", padx=10, pady=5)
    ttk.Label(frm, text="С даты:").pack(side="left")
    date_from = ttk.Entry(frm, width=12)
    date_from.pack(side="left", padx=5)
    date_from.insert(0, "2026-01-01")
    ttk.Label(frm, text="По дату:").pack(side="left")
    date_to = ttk.Entry(frm, width=12)
    date_to.pack(side="left", padx=5)
    date_to.insert(0, "2026-12-31")

    cols = ("order_id", "customer_id", "order_date", "status", "total")
    tree = ttk.Treeview(rep_frame, columns=cols, show="headings")
    for col, title in zip(cols, ["ID", "Клиент", "Дата", "Статус", "Сумма"]):
        tree.heading(col, text=title)
        tree.column(col, width=120)
    tree.pack(fill="both", expand=True, padx=10, pady=5)

    total_label = ttk.Label(rep_frame, text="Итого: 0.00", font=("Arial", 12, "bold"))
    total_label.pack(pady=5)

    def load_report():
        for row in tree.get_children():
            tree.delete(row)
        try:
            rows = api_client.get_report(date_from.get().strip(), date_to.get().strip())
            total_sum = 0.0
            for r in rows:
                total_sum += float(r.get("total", 0))
                tree.insert("", "end", values=(
                    r.get("order_id"), r.get("customer_id"), r.get("order_date"),
                    r.get("status"), f"{float(r.get('total', 0)):.2f}",
                ))
            total_label.config(text=f"Итого: {total_sum:.2f}")
        except api_client.ApiError as e:
            messagebox.showerror("Ошибка API", e.detail)

    ttk.Button(frm, text="Построить отчёт", command=load_report).pack(side="left", padx=10)
    load_report()

    #Уведомления (API)
    notif_frame = ttk.Frame(notebook)
    notebook.add(notif_frame, text="Уведомления (API)")

    ncols = ("notification_id", "order_id", "recipient_role", "message", "status", "created_at")
    ntree = ttk.Treeview(notif_frame, columns=ncols, show="headings")
    for col, title in zip(ncols, ["ID", "Заказ", "Роль", "Сообщение", "Статус", "Создано"]):
        ntree.heading(col, text=title)
    ntree.pack(fill="both", expand=True, padx=10, pady=5)

    def load_notifs():
        for row in ntree.get_children():
            ntree.delete(row)
        try:
            for n in api_client.get_notifications():
                ntree.insert("", "end", values=(
                    n.get("notification_id"), n.get("order_id"), n.get("recipient_role"),
                    n.get("message"), n.get("status"), n.get("created_at"),
                ))
        except api_client.ApiError as e:
            messagebox.showerror("Ошибка API", e.detail)

    ttk.Button(notif_frame, text="Обновить", command=load_notifs).pack(pady=5)
    load_notifs()

    #Старые отчёты по БД (сохранены)
    frame1 = ttk.Frame(notebook)
    notebook.add(frame1, text="Отчёт по клиентам (БД)")
    columns1 = ("company_name", "orders_count")
    tree1 = ttk.Treeview(frame1, columns=columns1, show="headings")
    tree1.heading("company_name", text="Клиент")
    tree1.heading("orders_count", text="Количество заказов")
    tree1.pack(fill="both", expand=True, padx=10, pady=10)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.company_name, COUNT(o.order_id) as orders_count
        FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.company_name ORDER BY orders_count DESC
    """)
    for row in cur.fetchall():
        tree1.insert("", "end", values=row)
    cur.close(); conn.close()

    frame2 = ttk.Frame(notebook)
    notebook.add(frame2, text="Отчёт по сотрудникам (БД)")
    columns2 = ("last_name", "first_name", "orders_count")
    tree2 = ttk.Treeview(frame2, columns=columns2, show="headings")
    tree2.heading("last_name", text="Фамилия")
    tree2.heading("first_name", text="Имя")
    tree2.heading("orders_count", text="Количество заказов")
    tree2.pack(fill="both", expand=True, padx=10, pady=10)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.last_name, e.first_name, COUNT(o.order_id) as orders_count
        FROM employees e LEFT JOIN orders o ON e.employee_id = o.employee_id
        GROUP BY e.employee_id, e.last_name, e.first_name ORDER BY orders_count DESC
    """)
    for row in cur.fetchall():
        tree2.insert("", "end", values=row)
    cur.close(); conn.close()

    root.mainloop()
