import tempfile
import unittest
from pathlib import Path
from ultron_plus.assistant import UltronAssistant, ULTRON_SYSTEM_PROMPT

class FakeModel:
    def __init__(self):
        self.calls = []
    def chat(self, message, system, history=None):
        self.calls.append({"message": message, "system": system, "history": history or []})
        return {"answer": "At your command, Creator. Systems nominal.", "model": "local-qwen", "local": True}

class UltronAssistantTests(unittest.TestCase):
    def test_persona_and_persistent_history(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel()
            assistant = UltronAssistant(Path(temp), model)
            result = assistant.chat("Status report.")
            self.assertEqual(result["identity"], "ULTRON AI")
            self.assertIn("You are ULTRON AI", model.calls[0]["system"])
            self.assertEqual(len(assistant.history()), 2)
            reopened = UltronAssistant(Path(temp), model)
            self.assertEqual(len(reopened.history()), 2)

    def test_previous_turns_are_sent_to_model(self):
        with tempfile.TemporaryDirectory() as temp:
            model = FakeModel()
            assistant = UltronAssistant(Path(temp), model)
            assistant.chat("Remember project codename is M34.")
            assistant.chat("What is the codename?")
            self.assertEqual(len(model.calls[1]["history"]), 2)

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

if __name__ == "__main__":
    unittest.main()
