import unittest
from unittest.mock import patch
from urllib.error import URLError
from ultron_plus.local_ai import LocalQwenAdapter

class LocalQwenTests(unittest.TestCase):
    def test_rejects_non_loopback_endpoint(self):
        with self.assertRaises(ValueError):
            LocalQwenAdapter("https://example.com")

    def test_rejects_invalid_message(self):
        client = LocalQwenAdapter()
        with self.assertRaises(ValueError):
            client.chat(" ")

    @patch.object(LocalQwenAdapter, "_request")
    def test_chat_uses_local_openai_compatible_endpoint(self, request):
        request.return_value = {"choices": [{"message": {"content": "Hello from Qwen"}}]}
        result = LocalQwenAdapter().chat("Hello")
        self.assertEqual(result["answer"], "Hello from Qwen")
        self.assertTrue(result["local"])
        self.assertEqual(request.call_args.args[0], "/v1/chat/completions")

    @patch.object(LocalQwenAdapter, "_request", side_effect=URLError("offline"))
    def test_health_reports_runtime_offline(self, request):
        self.assertFalse(LocalQwenAdapter().health_check()["ok"])

if __name__ == "__main__":
    unittest.main()
