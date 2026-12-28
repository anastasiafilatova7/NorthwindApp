"""Модуль интерфейса для роли Менеджер (заказы и клиенты) — практика 7"""
import tkinter as tk
from tkinter import ttk, messagebox
from db_config import get_connection
import api_client


def open_manager_window():
    root = tk.Tk()
    root.title("Менеджер - Northwind")
    root.geometry("1100x650")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    #Вкладка: Заказы (API)
    orders_frame = ttk.Frame(notebook)
    notebook.add(orders_frame, text="Заказы (API)")

    filter_frame = ttk.Frame(orders_frame)
    filter_frame.pack(fill="x", padx=10, pady=5)

    ttk.Label(filter_frame, text="Статус:").pack(side="left")
    status_var = tk.StringVar()
    status_entry = ttk.Entry(filter_frame, textvariable=status_var, width=12)
    status_entry.pack(side="left", padx=5)

    ttk.Label(filter_frame, text="Клиент:").pack(side="left")
    cust_var = tk.StringVar()
    cust_entry = ttk.Entry(filter_frame, textvariable=cust_var, width=10)
    cust_entry.pack(side="left", padx=5)

    columns = ("order_id", "customer_id", "order_date", "status", "idempotency_key")
    tree = ttk.Treeview(orders_frame, columns=columns, show="headings")
    for col, title in zip(columns, ["ID", "Клиент", "Дата", "Статус", "Idempotency"]):
        tree.heading(col, text=title)
        tree.column(col, width=150)
    tree.pack(fill="both", expand=True, padx=10, pady=5)

    def load_orders():
        for row in tree.get_children():
            tree.delete(row)
        try:
            orders = api_client.get_orders(
                status=status_var.get().strip() or None,
                customer_id=cust_var.get().strip() or None,
            )
            for o in orders:
                tree.insert("", "end", values=(
                    o.get("order_id"), o.get("customer_id"), o.get("order_date"),
                    o.get("status"), o.get("idempotency_key"),
                ))
        except api_client.ApiError as e:
            messagebox.showerror("Ошибка API", e.detail)

    ttk.Button(filter_frame, text="Найти", command=load_orders).pack(side="left", padx=5)
    ttk.Button(filter_frame, text="Обновить", command=load_orders).pack(side="left", padx=5)

    load_orders()

    #Вкладка: Создать заказ (API)
    create_frame = ttk.Frame(notebook)
    notebook.add(create_frame, text="Создать заказ (API)")

    ttk.Label(create_frame, text="Клиент (ID):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
    new_cust = ttk.Entry(create_frame, width=15)
    new_cust.grid(row=0, column=1, padx=5, pady=5)
    new_cust.insert(0, "ALFKI")

    ttk.Label(create_frame, text="Товар (ID):").grid(row=1, column=0, sticky="w", padx=5, pady=5)
    new_prod = ttk.Entry(create_frame, width=15)
    new_prod.grid(row=1, column=1, padx=5, pady=5)
    new_prod.insert(0, "1")

    ttk.Label(create_frame, text="Количество:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
    new_qty = ttk.Entry(create_frame, width=15)
    new_qty.grid(row=2, column=1, padx=5, pady=5)
    new_qty.insert(0, "2")

    ttk.Label(create_frame, text="Цена:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
    new_price = ttk.Entry(create_frame, width=15)
    new_price.grid(row=3, column=1, padx=5, pady=5)
    new_price.insert(0, "18.0")

    ttk.Label(create_frame, text="Idempotency-Key:").grid(row=4, column=0, sticky="w", padx=5, pady=5)
    new_idem = ttk.Entry(create_frame, width=25)
    new_idem.grid(row=4, column=1, padx=5, pady=5)
    new_idem.insert(0, "test-1")

    def do_create():
        try:
            items = [{
                "product_id": int(new_prod.get()),
                "quantity": int(new_qty.get()),
                "unit_price": float(new_price.get()),
                "discount": 0,
            }]
            result = api_client.create_order(
                customer_id=new_cust.get().strip(),
                items=items,
                idem_key=new_idem.get().strip() or None,
            )
            messagebox.showinfo("Успех", f"Заказ №{result['order_id']} создан (статус: {result['status']})")
            load_orders()
        except api_client.ApiError as e:
            messagebox.showerror("Ошибка API", e.detail)
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))

    ttk.Button(create_frame, text="Создать заказ", command=do_create).grid(row=5, column=0, columnspan=2, pady=10)

    #Вкладка: Уведомления (API)
    notif_frame = ttk.Frame(notebook)
    notebook.add(notif_frame, text="Уведомления (API)")

    notif_cols = ("notification_id", "order_id", "recipient_role", "message", "status", "created_at")
    notif_tree = ttk.Treeview(notif_frame, columns=notif_cols, show="headings")
    for col, title in zip(notif_cols, ["ID", "Заказ", "Роль", "Сообщение", "Статус", "Создано"]):
        notif_tree.heading(col, text=title)
    notif_tree.pack(fill="both", expand=True, padx=10, pady=5)

    def load_notifs():
        for row in notif_tree.get_children():
            notif_tree.delete(row)
        try:
            for n in api_client.get_notifications():
                notif_tree.insert("", "end", values=(
                    n.get("notification_id"), n.get("order_id"), n.get("recipient_role"),
                    n.get("message"), n.get("status"), n.get("created_at"),
                ))
        except api_client.ApiError as e:
            messagebox.showerror("Ошибка API", e.detail)

    ttk.Button(notif_frame, text="Обновить", command=load_notifs).pack(pady=5)
    load_notifs()

    #Вкладка: Заказы (локальная БД, старый функционал)
    db_frame = ttk.Frame(notebook)
    notebook.add(db_frame, text="Заказы (БД)")
    db_cols = ("order_id", "customer_id", "order_date")
    db_tree = ttk.Treeview(db_frame, columns=db_cols, show="headings")
    for col, title in zip(db_cols, ["ID", "Клиент", "Дата"]):
        db_tree.heading(col, text=title)
    db_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def load_db():
        for row in db_tree.get_children():
            db_tree.delete(row)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT order_id, customer_id, order_date FROM orders ORDER BY order_id DESC LIMIT 100")
        for row in cur.fetchall():
            db_tree.insert("", "end", values=row)
        cur.close()
        conn.close()

    ttk.Button(db_frame, text="Обновить", command=load_db).pack(pady=5)
    load_db()

    root.mainloop()
