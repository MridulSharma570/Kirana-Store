#!/usr/bin/env python3
"""
SMART INVENTORY HUB - Python Backend API
No PHP. No external packages required.
Uses Python standard library + SQLite.

Run:
  python backend_python/app.py
Open:
  http://localhost:5000
"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import json
import os
import sqlite3
import statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(__file__).resolve().parent / "smart_inventory.db"
HOST = "localhost"
PORT = 5000

DEFAULT_USERS = [
    ("Store Owner", "owner", "1234", "Owner"),
    ("Store Manager", "manager", "1234", "Manager"),
    ("Billing Staff", "employee", "1234", "Employee"),
]


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = db()
    cur = con.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS app_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            data TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    for name, username, password, role in DEFAULT_USERS:
        cur.execute(
            "INSERT OR IGNORE INTO users(name, username, password, role) VALUES (?, ?, ?, ?)",
            (name, username, password, role),
        )
    con.commit()
    con.close()


def read_json(handler):
    length = int(handler.headers.get("Content-Length", 0) or 0)
    if length <= 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def forecast_from_state(state):
    sales = state.get("sales", []) if isinstance(state, dict) else []
    products = state.get("products", []) if isinstance(state, dict) else []
    expenses = state.get("expenses", []) if isinstance(state, dict) else []
    customers = state.get("customers", []) if isinstance(state, dict) else []
    suppliers = state.get("suppliers", []) if isinstance(state, dict) else []

    daily = {}
    for sale in sales:
        date = str(sale.get("date", ""))[:10]
        daily[date] = daily.get(date, 0) + float(sale.get("grand", 0) or 0)
    values = list(daily.values()) or [0]
    avg_sales = statistics.mean(values)
    low_stock = [p for p in products if float(p.get("stock", 0) or 0) <= float(p.get("reorder", 0) or 0)]
    credit = sum(float(c.get("credit", 0) or 0) for c in customers)
    payables = sum(float(s.get("balance", 0) or 0) for s in suppliers)
    profit = sum(float(s.get("profit", 0) or 0) for s in sales)
    expense_total = sum(float(e.get("amount", 0) or 0) for e in expenses)
    score = max(20, min(98, 82 + (8 if profit > expense_total else -12) - len(low_stock) * 3 - (8 if credit > 5000 else 0) - (8 if payables > 10000 else 0)))

    return {
        "predicted_tomorrow_sales": round(avg_sales, 2),
        "business_health_score": round(score),
        "low_stock_count": len(low_stock),
        "customer_credit": round(credit, 2),
        "supplier_payables": round(payables, 2),
        "net_profit": round(profit - expense_total, 2),
        "message": f"Average daily sales are ₹{avg_sales:.0f}. {len(low_stock)} products need reorder. Net estimate is ₹{profit - expense_total:.0f}.",
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.path = "/index.html"
            return super().do_GET()
        if path == "/api/ping":
            return self.send_json({"ok": True, "mode": "python-sqlite-backend", "database": str(DB_PATH.name)})
        if path == "/api/store":
            con = db()
            row = con.execute("SELECT data, updated_at FROM app_state WHERE id = 1").fetchone()
            con.close()
            if not row:
                return self.send_json({"ok": True, "empty": True, "data": None})
            return self.send_json({"ok": True, "empty": False, "updated_at": row["updated_at"], "data": json.loads(row["data"])})
        if path == "/api/forecast":
            con = db()
            row = con.execute("SELECT data FROM app_state WHERE id = 1").fetchone()
            con.close()
            state = json.loads(row["data"]) if row else {}
            return self.send_json({"ok": True, "forecast": forecast_from_state(state)})
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        data = read_json(self)
        if data is None:
            return self.send_json({"ok": False, "error": "Invalid JSON"}, 400)

        if path == "/api/login":
            username = str(data.get("username", "")).strip()
            password = str(data.get("password", ""))
            role = str(data.get("role", ""))
            con = db()
            row = con.execute(
                "SELECT id, name, username, role FROM users WHERE username=? AND password=? AND role=?",
                (username, password, role),
            ).fetchone()
            con.close()
            if not row:
                return self.send_json({"ok": False, "error": "Invalid login"}, 401)
            return self.send_json({"ok": True, "user": dict(row)})

        if path == "/api/register":
            name = str(data.get("name", "")).strip()
            username = str(data.get("username", "")).strip()
            password = str(data.get("password", ""))
            role = str(data.get("role", "Employee"))
            if not name or not username or not password:
                return self.send_json({"ok": False, "error": "Missing required fields"}, 400)
            try:
                con = db()
                con.execute(
                    "INSERT INTO users(name, username, password, role) VALUES (?, ?, ?, ?)",
                    (name, username, password, role),
                )
                con.commit()
                con.close()
                return self.send_json({"ok": True})
            except sqlite3.IntegrityError:
                return self.send_json({"ok": False, "error": "Username already exists"}, 409)

        if path == "/api/store":
            now = datetime.now().isoformat(timespec="seconds")
            data["_backend_saved_at"] = now
            text = json.dumps(data, ensure_ascii=False)
            con = db()
            con.execute(
                "INSERT INTO app_state(id, data, updated_at) VALUES(1, ?, ?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at",
                (text, now),
            )
            con.execute("INSERT INTO audit_logs(action) VALUES(?)", ("Saved full store state",))
            con.commit()
            con.close()
            return self.send_json({"ok": True, "saved_at": now, "database": str(DB_PATH.name)})

        if path == "/api/forecast":
            state = data.get("state", data)
            return self.send_json({"ok": True, "forecast": forecast_from_state(state)})

        return self.send_json({"ok": False, "error": "Unknown API route"}, 404)


def main():
    init_db()
    os.chdir(ROOT)
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("SMART INVENTORY HUB Python Backend")
    print(f"Database: {DB_PATH}")
    print(f"Open: http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")


if __name__ == "__main__":
    main()
