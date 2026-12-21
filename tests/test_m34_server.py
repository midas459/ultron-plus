import json, os, tempfile, threading, unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from pathlib import Path

class M34ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        os.environ["ULTRON_STATE_DIR"] = str(Path(cls.temp.name) / "state")
        from ultron_plus import m34_server
        cls.module = m34_server
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), m34_server.Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:" + str(cls.httpd.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=2)
        cls.temp.cleanup()
        os.environ.pop("ULTRON_STATE_DIR", None)

    def request(self, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        req = Request(self.base + path, data=data,
                      headers={"Content-Type":"application/json"} if data else {})
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, json.loads(response.read())
        except Exception as exc:
            if hasattr(exc, "code"):
                return exc.code, json.loads(exc.read())
            raise

    def test_plugin_directory_exposes_100_plus_two_extensions(self):
        status, data = self.request("/api/plugins")
        self.assertEqual(status, 200)
        self.assertEqual(data["master_plugin_count"], 100)
        self.assertEqual(len(data["plugins"]), 102)

    def test_health_and_enable_routes_are_safe_without_adapter(self):
        status, data = self.request("/api/plugins/obsidian/health", {})
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "unhealthy")
        status, data = self.request("/api/plugins/obsidian/enable", {})
        self.assertEqual(status, 409)
        self.assertIn("health check", data["error"])

    def test_local_sqlite_plugin_can_be_health_checked_and_enabled(self):
        status, data = self.request("/api/plugins/sqlite/health", {})
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "healthy")
        status, data = self.request("/api/plugins/sqlite/permissions/grant", {"permission":"local_read"})
        self.assertEqual(status, 200)
        status, data = self.request("/api/plugins/sqlite/enable", {})
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "enabled")

    def test_mission_endpoint_persists_mission(self):
        status, data = self.request("/api/missions", {"goal":"Check M34 plugin manager"})
        self.assertEqual(status, 201)
        self.assertTrue(data["id"])

if __name__ == "__main__":
    unittest.main()
