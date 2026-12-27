"""KingMart local teaching app. Use synthetic data only."""
import json, os, sqlite3, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

PRODUCTS = {"Notebook": 499, "Backpack": 2999, "Pen": 125}
DB = Path(os.getenv("DB_PATH", "data/orders.db"))
VERSION = os.getenv("VERSION", "v1")
CATALOG = os.getenv("CATALOG_ONLY") == "1"
counts = {"requests": 0, "errors": 0}
lock = threading.Lock()

def initialize():
    if not CATALOG:
        DB.parent.mkdir(exist_ok=True, parents=True)
        with sqlite3.connect(DB) as db:
            db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, item TEXT)")

class Handler(BaseHTTPRequestHandler):
    def reply(self, body, status=200, mime="application/json"):
        with lock:
            counts["requests"] += 1
            counts["errors"] += int(status >= 500)
        data = (json.dumps(body) if mime == "application/json" else body).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            bad = os.getenv("FAIL_HEALTH") == "1"
            return self.reply({"ok": not bad, "version": VERSION}, 503 if bad else 200)
        if path == "/products":
            return self.reply(PRODUCTS)
        if path == "/metrics":
            with lock:
                data = "".join(f"kingmart_{k}_total {v}\n" for k,v in counts.items())
            return self.reply(data, mime="text/plain; version=0.0.4")
        if path == "/orders" and not CATALOG:
            with sqlite3.connect(DB) as db:
                return self.reply(db.execute("SELECT id,item FROM orders ORDER BY id").fetchall())
        if path == "/":
            items = "".join(f"<li>{k} &middot; ${v/100:.2f}</li>" for k,v in PRODUCTS.items())
            return self.reply("<title>KingMart</title><h1>KingMart</h1><ul>"+items+"</ul><a href='/health'>Release health</a>", mime="text/html")
        self.reply({"error":"missing"},404)

    def do_POST(self):
        if self.path != "/orders" or CATALOG:
            return self.reply({},404)
        length = int(self.headers.get("Content-Length",0))
        if not 0 < length <= 80:
            return self.reply({},400)
        item = self.rfile.read(length).decode(errors="replace")
        if item not in PRODUCTS:
            return self.reply({"error":"unknown product"},400)
        with sqlite3.connect(DB) as db:
            order = db.execute("INSERT INTO orders(item) VALUES (?)",(item,)).lastrowid
        self.reply({"id": order},201)

if __name__ == "__main__":
    initialize()
    ThreadingHTTPServer((os.getenv("HOST","127.0.0.1"),8080), Handler).serve_forever()
