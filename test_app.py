"""HTTP integration tests using independent temporary databases and real sockets."""
import concurrent.futures
import http.client
import json
import os
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class Store(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name, value in {
            "DB": Path(tmp.name) / "test.db",
            "CATALOG": False,
            "VERSION": "test-version",
            "counts": {"requests": 0, "errors": 0},
        }.items():
            self.enterContext(patch.object(app, name, value))
        self.enterContext(patch.dict(os.environ, FAIL_HEALTH="0"))
        app.initialize()
        self.start_server()

    def start_server(self):
        self.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.server.daemon_threads = False
        self.server.block_on_close = True
        thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def request(self, path, method="GET", body=None, headers=None):
        con = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=7)
        try:
            con.request(method, path, body=body, headers=headers or {})
            response = con.getresponse()
            raw = response.read()
            return response.status, dict(response.getheaders()), raw
        finally:
            con.close()

    def assert_json(self, path, status, expected, method="GET", body=None, headers=None):
        actual, hdr, raw = self.request(path, method, body, headers)
        self.assertEqual(actual, status)
        self.assertEqual(hdr["Content-Type"], "application/json")
        self.assertEqual(int(hdr["Content-Length"]), len(raw))
        self.assertEqual(json.loads(raw), expected)

    def read(self, path):
        status, _, raw = self.request(path)
        self.assertEqual(status, 200)
        return json.loads(raw)

    def post_json(self, payload):
        return self.request("/orders", "POST", json.dumps(payload),
                            {"Content-Type": "application/json"})

    def test_catalog(self):
        self.assertEqual(self.read("/products")["Pen"], 125)
        self.assertEqual(self.read("/products")["Notebook"], 499)

    def test_order(self):
        self.assert_json("/orders", 201, {"id": 1}, "POST", b"Pen",
                         {"Content-Type": "application/x-www-form-urlencoded"})
        self.assertEqual(self.read("/orders"), [[1, "Pen"]])

    def test_json_order(self):
        self.assert_json("/orders", 201, {"id": 1}, "POST", '{"item":"Notebook"}',
                         {"Content-Type": "application/json; charset=utf-8"})
        self.assertEqual(self.read("/orders"), [[1, "Notebook"]])

    def test_plain_text(self):
        self.assert_json("/orders", 201, {"id": 1}, "POST", "Backpack",
                         {"Content-Type": "text/plain"})

    def test_reject(self):
        self.assert_json("/orders", 400, {"error": "unknown product"}, "POST", b"Unknown")
        self.assertEqual(self.read("/orders"), [])

    def test_invalid_json(self):
        self.assert_json("/orders", 400, {"error": "invalid request body"}, "POST",
                         "{broken", {"Content-Type": "application/json"})
        self.assertEqual(self.read("/orders"), [])

    def test_invalid_json_shapes(self):
        for value in ([], None, "Pen", {}, {"item": 3}, {"item": None}, {"item": []}):
            with self.subTest(value=value):
                status, _, _ = self.post_json(value)
                self.assertEqual(status, 400)
        self.assertEqual(self.read("/orders"), [])

    def test_unknown_json_product(self):
        self.assertEqual(self.post_json({"item": "Banana"})[0], 400)
        self.assertEqual(self.read("/orders"), [])

    def test_empty_body(self):
        self.assert_json("/orders", 400, {"error": "empty request body"}, "POST", b"")

    def test_bad_content_length(self):
        for value in ("abc", "-1", "1.5"):
            with self.subTest(value=value):
                self.assert_json("/orders", 400, {"error": "invalid Content-Length"},
                                 "POST", b"", {"Content-Length": value})

    def raw_request(self, request):
        with socket.create_connection(("127.0.0.1", self.server.server_port), timeout=7) as sock:
            sock.sendall(request)
            sock.shutdown(socket.SHUT_WR)
            with sock.makefile("rb") as stream:
                return stream.read()

    def test_duplicate_content_length(self):
        raw = self.raw_request(b"POST /orders HTTP/1.1\r\nHost: localhost\r\n"
                               b"Content-Length: 3\r\nContent-Length: 3\r\n\r\nPen")
        self.assertIn(b"400 Bad Request", raw)
        self.assertEqual(self.read("/orders"), [])

    def test_transfer_encoding(self):
        raw = self.raw_request(b"POST /orders HTTP/1.1\r\nHost: localhost\r\n"
                               b"Transfer-Encoding: chunked\r\n\r\n3\r\nPen\r\n0\r\n\r\n")
        self.assertIn(b"400 Bad Request", raw)
        self.assertEqual(self.read("/orders"), [])

    def test_incomplete_body(self):
        raw = self.raw_request(b"POST /orders HTTP/1.1\r\nHost: localhost\r\n"
                               b"Content-Length: 10\r\n\r\nPen")
        self.assertIn(b"400 Bad Request", raw)
        self.assertIn(b"incomplete request body", raw)
        self.assertEqual(self.read("/orders"), [])

    def test_oversized_body(self):
        self.assert_json("/orders", 413, {"error": "request body too large"},
                         "POST", b"x" * (app.MAX_BODY + 1))

    def test_invalid_utf8(self):
        self.assert_json("/orders", 400, {"error": "invalid request body"}, "POST",
                         b"\xff", {"Content-Type": "text/plain"})

    def test_unsupported_content_type(self):
        self.assert_json("/orders", 415, {"error": "unsupported media type"},
                         "POST", b"Pen", {"Content-Type": "application/xml"})

    def test_health(self):
        self.assert_json("/health", 200, {"ok": True, "version": "test-version"})
        with patch.dict(os.environ, FAIL_HEALTH="1"):
            self.assert_json("/health", 503, {"ok": False, "version": "test-version"})
        self.assert_json("/health", 200, {"ok": True, "version": "test-version"})

    def test_missing_endpoint(self):
        self.assert_json("/missing", 404, {"error": "missing"})
        self.assert_json("/missing", 404, {"error": "missing"}, "POST", b"Pen")

    def test_method_not_allowed(self):
        status, headers, raw = self.request("/orders", "DELETE")
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "GET, HEAD, POST")
        self.assertEqual(json.loads(raw), {"error": "method not allowed"})
        status, headers, _ = self.request("/products", "POST", b"Pen")
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "GET, HEAD")

    def test_query_string(self):
        self.assert_json("/orders?source=test", 201, {"id": 1}, "POST", b"Pen")
        self.assertEqual(self.read("/orders?source=test"), [[1, "Pen"]])

    def test_head(self):
        status, headers, body = self.request("/products", "HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_metrics(self):
        self.read("/products")
        self.post_json({"item": "Unknown"})
        with patch.dict(os.environ, FAIL_HEALTH="1"):
            self.request("/health")
        status, headers, raw = self.request("/metrics")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "text/plain; version=0.0.4")
        self.assertIn(b"kingmart_requests_total 3\n", raw)
        self.assertIn(b"kingmart_errors_total 1\n", raw)

    def test_catalog_only(self):
        with patch.object(app, "CATALOG", True):
            self.assertEqual(self.read("/products")["Pen"], 125)
            self.assert_json("/orders", 404, {"error": "missing"})
            self.assert_json("/orders", 404, {"error": "missing"}, "POST", b"Pen")

    def test_database_failure(self):
        with patch.object(app, "DB", app.DB / "unavailable"):
            self.assert_json("/orders", 503, {"error": "database unavailable"})
            self.assert_json("/orders", 503, {"error": "database unavailable"}, "POST", b"Pen")
        self.assertEqual(self.read("/orders"), [])

    def test_persistence_after_restart(self):
        self.assertEqual(self.post_json({"item": "Pen"})[0], 201)
        self.server.shutdown()
        self.server.server_close()
        app.initialize()
        self.start_server()
        self.assertEqual(self.read("/orders"), [[1, "Pen"]])

    def test_concurrent_orders(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            outcomes = list(pool.map(self.post_json, [{"item": "Pen"}] * 8))
        self.assertTrue(all(result[0] == 201 for result in outcomes))
        rows = self.read("/orders")
        self.assertEqual(len(rows), 8)
        self.assertEqual(len({row[0] for row in rows}), 8)


if __name__ == "__main__":
    unittest.main()
