"""KingMart local teaching app. Use synthetic data only."""
import json
import os
import sqlite3
import threading
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

PRODUCTS = {"Notebook": 499, "Backpack": 2999, "Pen": 125}
DB = Path(os.getenv("DB_PATH", "data/orders.db"))
VERSION = os.getenv("VERSION", "v1")
CATALOG = os.getenv("CATALOG_ONLY") == "1"
MAX_BODY = 1024
counts = {"requests": 0, "errors": 0}
lock = threading.Lock()


def initialize():
    if not CATALOG:
        DB.parent.mkdir(exist_ok=True, parents=True)
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, item TEXT NOT NULL)")


class Handler(BaseHTTPRequestHandler):
    # Bound how long a stalled client can hold a connection.
    timeout = 5

    def reply(self, body, status=200, mime="application/json", headers=None):
        data = (json.dumps(body) if mime == "application/json" else body).encode("utf-8")
        with lock:
            counts["requests"] += 1
            counts["errors"] += int(status >= 500)
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def database_error(self, error):
        self.log_error("Database operation failed: %s", error)
        return self.reply({"error": "database unavailable"}, 503)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            bad = os.getenv("FAIL_HEALTH") == "1"
            return self.reply({"ok": not bad, "version": VERSION}, 503 if bad else 200)
        if path == "/products":
            return self.reply(PRODUCTS)
        if path == "/metrics":
            with lock:
                data = "".join(f"kingmart_{k}_total {v}\n" for k, v in counts.items())
            return self.reply(data, mime="text/plain; version=0.0.4")
        if path == "/orders" and not CATALOG:
            try:
                with closing(sqlite3.connect(DB)) as db:
                    rows = db.execute("SELECT id,item FROM orders ORDER BY id").fetchall()
            except sqlite3.Error as error:
                return self.database_error(error)
            return self.reply(rows)
        if path == "/":
            items = "".join(f"<li>{k} &middot; ${v/100:.2f}</li>" for k, v in PRODUCTS.items())
            return self.reply("<title>KingMart</title><h1>KingMart</h1><ul>" +
                              items + "</ul><a href='/health'>Release health</a>", mime="text/html")
        return self.reply({"error": "missing"}, 404)

    def do_HEAD(self):
        return self.do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/orders" or CATALOG:
            return self.method_not_allowed()
        if self.headers.get("Transfer-Encoding") is not None:
            return self.reply({"error": "transfer encoding not supported"}, 400)
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdigit():
            return self.reply({"error": "invalid Content-Length"}, 400)
        try:
            length = int(lengths[0])
        except ValueError:
            return self.reply({"error": "invalid Content-Length"}, 400)
        if length == 0:
            return self.reply({"error": "empty request body"}, 400)
        if length > MAX_BODY:
            return self.reply({"error": "request body too large"}, 413)

        content_type = self.headers.get_content_type()
        if content_type not in ("application/json", "text/plain", "application/x-www-form-urlencoded"):
            return self.reply({"error": "unsupported media type"}, 415)
        try:
            raw = self.rfile.read(length)
        except TimeoutError:
            return self.reply({"error": "request body timed out"}, 408)
        if len(raw) != length:
            return self.reply({"error": "incomplete request body"}, 400)
        try:
            body = raw.decode("utf-8")
            if content_type == "application/json":
                payload = json.loads(body)
                if not isinstance(payload, dict) or not isinstance(payload.get("item"), str):
                    return self.reply({"error": "item must be a string"}, 400)
                item = payload["item"]
            else:
                # Legacy compatibility: curl -d Pen sends a bare product name.
                item = body
        except (UnicodeDecodeError, ValueError, RecursionError):
            return self.reply({"error": "invalid request body"}, 400)
        if item not in PRODUCTS:
            return self.reply({"error": "unknown product"}, 400)
        try:
            with closing(sqlite3.connect(DB)) as db, db:
                order = db.execute("INSERT INTO orders(item) VALUES (?)", (item,)).lastrowid
        except sqlite3.Error as error:
            return self.database_error(error)
        return self.reply({"id": order}, 201)

    def method_not_allowed(self):
        path = urlparse(self.path).path
        allowed = {"/", "/health", "/products", "/metrics"}
        if not CATALOG:
            allowed.add("/orders")
        if path not in allowed:
            return self.reply({"error": "missing"}, 404)
        methods = "GET, HEAD, POST" if path == "/orders" else "GET, HEAD"
        return self.reply({"error": "method not allowed"}, 405, headers={"Allow": methods})

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = method_not_allowed


if __name__ == "__main__":
    initialize()
    with ThreadingHTTPServer((os.getenv("HOST", "127.0.0.1"), 8080), Handler) as server:
        server.serve_forever()
