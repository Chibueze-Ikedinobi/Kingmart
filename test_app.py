import os, tempfile, unittest, threading, json
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from unittest.mock import patch
import app

class Store(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app.DB = Path(tmp.name)/"test.db"
        app.initialize()
        server = app.ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = "http://127.0.0.1:%d" % server.server_port
    def read(self,path,data=None):
        with urlopen(self.url+path,data,timeout=3) as r:
            return json.load(r)
    def test_catalog(self):
        self.assertEqual(self.read("/products")["Pen"],125)
    def test_order(self):
        self.read("/orders",b"Pen")
        self.assertEqual(self.read("/orders"),[[1,"Pen"]])
    def test_reject(self):
        with self.assertRaises(HTTPError) as err:
            self.read("/orders",b"Unknown")
        self.assertEqual(err.exception.code,400)
    def test_health(self):
        self.assertTrue(self.read("/health")["ok"])
        with patch.dict(os.environ,FAIL_HEALTH="1"):
            with self.assertRaises(HTTPError) as err:
                self.read("/health")
            self.assertEqual(err.exception.code,503)
