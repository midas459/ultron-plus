import json, tempfile, unittest
from pathlib import Path
from ultron_plus.plugins import PluginCatalog

ROOT = Path(__file__).resolve().parents[1]

class PluginCatalogTests(unittest.TestCase):
    def test_master_catalog_has_100_unique_plugins(self):
        catalog = PluginCatalog(ROOT / "config" / "plugin-catalog.json")
        self.assertEqual(len(catalog.plugins), 100)
        self.assertEqual(len({p["id"] for p in catalog.plugins}), 100)

    def test_required_integrations_are_present(self):
        catalog = PluginCatalog(ROOT / "config" / "plugin-catalog.json")
        for plugin_id in ("supabase", "browser-use", "crawl4ai", "wasmtime",
                          "mujoco", "freecad", "ros2"):
            self.assertEqual(catalog.get(plugin_id)["id"], plugin_id)
        data = json.loads((ROOT / "config" / "plugin-catalog.json").read_text())
        self.assertEqual({p["id"] for p in data["workspace_extensions"]},
                         {"obsidian", "notion"})

    def test_manifest_validation_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            plugin = {"id":"same","name":"A","version":"1","category":"x",
                      "status":"specified","capabilities":[],"permissions":[],
                      "dependencies":[],"configuration_schema":{},"health_check":{}}
            path.write_text(json.dumps({"plugins":[plugin,plugin]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                PluginCatalog(path)

    def test_filtering(self):
        catalog = PluginCatalog(ROOT / "config" / "plugin-catalog.json")
        self.assertEqual(len(catalog.list(category="communication")), 9)

if __name__ == "__main__":
    unittest.main()
