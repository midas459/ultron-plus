import tempfile, unittest
from pathlib import Path
from ultron_plus.plugin_manager import PluginManager

class Adapter:
    def health_check(self):
        return {"ok": True}

MANIFESTS = [
    {"id":"local-demo","name":"Local Demo","version":"1","category":"test",
     "status":"specified","capabilities":["read"],"permissions":["local_read"],
     "dependencies":[],"configuration_schema":{},"health_check":{}},
    {"id":"remote-demo","name":"Remote Demo","version":"1","category":"test",
     "status":"specified","capabilities":["fetch"],"permissions":["network"],
     "dependencies":[],"configuration_schema":{},"health_check":{}}
]

class PluginManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.manager = PluginManager(Path(self.tmp.name), MANIFESTS)
    def tearDown(self):
        self.tmp.cleanup()

    def test_plugins_start_disabled_and_adapter_missing(self):
        item = self.manager.get_plugin("local-demo")
        self.assertFalse(item["runtime"]["enabled"])
        self.assertEqual(self.manager.health_check("local-demo")["status"], "adapter_missing")
        with self.assertRaises(RuntimeError):
            self.manager.request_enable("local-demo")

    def test_local_adapter_requires_declared_grant_and_can_enable(self):
        self.manager.register_adapter("local-demo", Adapter())
        with self.assertRaises(PermissionError):
            self.manager.request_enable("local-demo")
        self.manager.grant_permission("local-demo", "local_read")
        self.assertEqual(self.manager.request_enable("local-demo")["status"], "enabled")
        self.assertTrue(self.manager.get_plugin("local-demo")["runtime"]["enabled"])

    def test_network_enablement_requires_approval(self):
        self.manager.register_adapter("remote-demo", Adapter())
        self.manager.grant_permission("remote-demo", "network")
        result = self.manager.request_enable("remote-demo")
        self.assertEqual(result["status"], "approval_required")
        resolved = self.manager.resolve_approval(result["approval_id"], True)
        self.assertEqual(resolved["status"], "approved")
        self.assertTrue(resolved["plugin"]["runtime"]["enabled"])

    def test_revoke_disables_when_last_grant_removed(self):
        self.manager.register_adapter("local-demo", Adapter())
        self.manager.grant_permission("local-demo", "local_read")
        self.manager.request_enable("local-demo")
        self.manager.revoke_permission("local-demo", "local_read")
        self.assertFalse(self.manager.get_plugin("local-demo")["runtime"]["enabled"])

    def test_secret_configuration_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.configure("remote-demo", {"api_key":"do-not-store"})

    def test_state_persists_across_manager_instances(self):
        self.manager.configure("local-demo", {"theme":"dark"})
        other = PluginManager(Path(self.tmp.name), MANIFESTS)
        self.assertEqual(other.get_plugin("local-demo")["runtime"]["config"]["theme"], "dark")

if __name__ == "__main__":
    unittest.main()
