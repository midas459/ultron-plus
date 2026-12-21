import json
import tempfile
import unittest
from pathlib import Path
from ultron_plus.assistant import UltronAssistant

class FakeModel:
    def __init__(self, responses=None):
        self.calls = []
        self.responses = list(responses or [])
    def chat(self, message, system, history=None):
        self.calls.append({"message": message, "system": system, "history": history or []})
        answer = self.responses.pop(0) if self.responses else "At your command, Creator. Systems nominal."
        return {"answer": answer, "model": "local-qwen", "local": True}

class FakeTools:
    def __init__(self):
        self.calls = []
    def list_tools(self):
        return [
            {"id":"system.status","description":"Read local status","permission":"local_read","approval":False},
            {"id":"missions.create","description":"Create mission","permission":"local_write","approval":True}
        ]
    def invoke(self, tool_id, arguments):
        self.calls.append((tool_id, arguments))
        if tool_id == "system.status":
            return {"status":"completed","tool_id":tool_id,"result":{"status":"online","audit_valid":True}}
        if tool_id == "missions.create":
            return {"status":"approval_required","approval_id":"approval-1","tool_id":tool_id}
        raise KeyError("Tool is not registered.")

class UltronAssistantTests(unittest.TestCase):
    def test_persona_and_persistent_history(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel()
            assistant = UltronAssistant(Path(temp), model)
            result = assistant.chat("Status report.")
            self.assertEqual(result["identity"], "ULTRON AI")
            self.assertIn("You are ULTRON AI", model.calls[-1]["system"])
            self.assertEqual(len(assistant.history()), 2)
            reopened = UltronAssistant(Path(temp), model)
            self.assertEqual(len(reopened.history()), 2)

    def test_previous_turns_are_sent_to_model(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel()
            assistant = UltronAssistant(Path(temp), model)
            assistant.chat("Remember project codename is M34.")
            assistant.chat("What is the codename?")
            self.assertEqual(len(model.calls[-1]["history"]), 2)

    def test_clear_memory(self):
        with tempfile.TemporaryDirectory() as temp:
            assistant = UltronAssistant(Path(temp), FakeModel())
            assistant.chat("Hello.")
            assistant.clear()
            self.assertEqual(assistant.history(), [])

    def test_rejects_empty_message(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                UltronAssistant(Path(temp), FakeModel()).chat(" ")

    def test_ai_can_select_and_run_read_only_tool(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel([json.dumps({"action":"tool","tool_id":"system.status","arguments":{}}), "Status is online and the audit is valid."])
            tools = FakeTools()
            result = UltronAssistant(Path(temp), model, tools).chat("Check system status.")
            self.assertEqual(tools.calls, [("system.status", {})])
            self.assertEqual(result["tool"]["status"], "completed")
            self.assertIn("audit is valid", result["answer"])

    def test_ai_tool_write_waits_for_creator_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel([json.dumps({"action":"tool","tool_id":"missions.create","arguments":{"goal":"Inspect M34"}})])
            tools = FakeTools()
            result = UltronAssistant(Path(temp), model, tools).chat("Create a mission to inspect M34.")
            self.assertEqual(result["tool"]["status"], "approval_required")
            self.assertEqual(tools.calls, [("missions.create", {"goal":"Inspect M34"})])
            self.assertIn("approval", result["answer"].lower())

    def test_invalid_or_unknown_ai_tool_selection_is_rejected_safely(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel([json.dumps({"action":"tool","tool_id":"shell.execute","arguments":{"command":"whoami"}}), "I cannot access shell execution."])
            tools = FakeTools()
            result = UltronAssistant(Path(temp), model, tools).chat("Run a shell command.")
            self.assertEqual(result["tool"]["status"], "completed") if "tool" in result else self.assertNotIn("tool", result)
            self.assertEqual(tools.calls, [])
            self.assertIn("cannot access", result["answer"])

if __name__ == "__main__":
    unittest.main()
