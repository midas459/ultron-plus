import tempfile, unittest
from pathlib import Path
from ultron_plus.core import PolicyEngine, UltronCore, hash_action

class PolicyTests(unittest.TestCase):
    def test_read_only_local_action_allowed(self):
        self.assertEqual(PolicyEngine().evaluate({"side_effect":False,"network":False,"cost":0,"authorized_scope":True})["status"],"allowed")
    def test_side_effect_needs_exact_approval(self):
        a={"side_effect":True,"network":False,"cost":0,"authorized_scope":True}
        self.assertEqual(PolicyEngine().evaluate(a)["status"],"approval_required")
        self.assertEqual(PolicyEngine().evaluate(a,hash_action(a))["status"],"allowed")
    def test_unknown_cost_requires_approval(self):
        self.assertEqual(PolicyEngine().evaluate({"side_effect":False,"authorized_scope":True})["status"],"approval_required")
    def test_out_of_scope_denied(self):
        self.assertEqual(PolicyEngine().evaluate({"authorized_scope":False,"cost":0})["status"],"denied")

class MissionTests(unittest.TestCase):
    def test_mission_artifact_and_audit_chain(self):
        with tempfile.TemporaryDirectory() as d:
            core=UltronCore(d); m=core.create_mission("Summarize a document")
            result=core.run_summary(m["id"],"First sentence. Second sentence. Third sentence. Fourth sentence.")
            self.assertEqual(result["mission"]["status"],"completed")
            self.assertTrue(Path(result["mission"]["artifact"]).exists())
            self.assertEqual(result["summary"],"First sentence. Second sentence. Third sentence.")
            self.assertTrue(core.verify_audit())
    def test_empty_input_fails_safely(self):
        with tempfile.TemporaryDirectory() as d:
            core=UltronCore(d); m=core.create_mission("Summarize empty input")
            with self.assertRaises(ValueError): core.run_summary(m["id"]," ")
            self.assertEqual(core.get_mission(m["id"])["status"],"failed")
            self.assertTrue(core.verify_audit())

if __name__=="__main__": unittest.main()
