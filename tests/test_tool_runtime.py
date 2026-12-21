import tempfile
import unittest
from pathlib import Path
from ultron_plus.core import UltronCore
from ultron_plus.tool_runtime import ToolRuntime

class ToolRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.core = UltronCore(Path(self.temp.name))
        self.tools = ToolRuntime(Path(self.temp.name), self.core)

    def tearDown(self):
        self.temp.cleanup()

    def test_read_only_status_tool_runs_without_approval(self):
        result = self.tools.invoke("system.status", {})
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["result"]["audit_valid"])

    def test_mission_creation_requires_approval(self):
        request = self.tools.invoke("missions.create", {"goal": "Inspect M34"})
        self.assertEqual(request["status"], "approval_required")
        self.assertEqual(self.tools.list_approvals()[0]["status"], "pending")
        self.assertEqual(self.tools._missions_list({})["missions"], [])

    def test_approved_mission_creation_executes_exact_action(self):
        request = self.tools.invoke("missions.create", {"goal": "Inspect M34"})
        result = self.tools.resolve(request["approval_id"], True)
        self.assertEqual(result["status"], "approved")
        self.assertEqual(result["result"]["goal"], "Inspect M34")
        self.assertEqual(len(self.tools._missions_list({})["missions"]), 1)

    def test_rejected_tool_request_does_not_execute(self):
        request = self.tools.invoke("missions.create", {"goal": "Do not run"})
        result = self.tools.resolve(request["approval_id"], False)
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(self.tools._missions_list({})["missions"], [])

    def test_unknown_tools_and_extra_read_arguments_are_rejected(self):
        with self.assertRaises(KeyError):
            self.tools.invoke("shell.execute", {"command": "echo unsafe"})
        with self.assertRaises(ValueError):
            self.tools.invoke("system.status", {"extra": True})

    def test_approval_is_one_shot(self):
        request = self.tools.invoke("missions.create", {"goal": "One time"})
        self.tools.resolve(request["approval_id"], True)
        with self.assertRaises(ValueError):
            self.tools.resolve(request["approval_id"], True)

if __name__ == "__main__":
    unittest.main()
