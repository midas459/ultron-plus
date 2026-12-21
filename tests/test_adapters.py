import tempfile, unittest
from pathlib import Path
from ultron_plus.adapters import ObsidianVaultAdapter, SQLiteCoreAdapter
from ultron_plus.core import UltronCore

class ObsidianAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vault = self.root / "Vault"
        self.vault.mkdir()
        (self.vault / "Project.md").write_text("# ULTRON\nPlugin Lab roadmap", encoding="utf-8")
        self.adapter = ObsidianVaultAdapter(lambda: {"vault_path": str(self.vault)}, allowed_roots=[self.root])
    def tearDown(self):
        self.temp.cleanup()
    def test_health_list_read_and_search(self):
        self.assertTrue(self.adapter.health_check()["ok"])
        self.assertEqual(self.adapter.list_notes()[0]["path"], "Project.md")
        self.assertIn("Plugin Lab", self.adapter.read_note("Project.md")["content"])
        self.assertEqual(len(self.adapter.search("roadmap")), 1)
    def test_rejects_traversal(self):
        with self.assertRaises(ValueError):
            self.adapter.read_note("../outside.md")
    def test_rejects_unconfigured_vault(self):
        adapter = ObsidianVaultAdapter(lambda: {}, allowed_roots=[self.root])
        self.assertFalse(adapter.health_check()["ok"])
        with self.assertRaises(RuntimeError):
            adapter.list_notes()

class SQLiteAdapterTests(unittest.TestCase):
    def test_core_database_health(self):
        with tempfile.TemporaryDirectory() as directory:
            core = UltronCore(directory)
            self.assertTrue(SQLiteCoreAdapter(core).health_check()["ok"])

if __name__ == "__main__":
    unittest.main()
