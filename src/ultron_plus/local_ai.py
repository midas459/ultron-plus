"""Local Qwen-compatible model client for llama.cpp's OpenAI-compatible server."""
from __future__ import annotations
import json
import os
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen
from urllib.parse import urlparse

class LocalQwenAdapter:
    """Talks only to a loopback llama.cpp server; never sends prompts to cloud APIs."""
    def __init__(self, endpoint: str | None = None, timeout: float = 90.0):
        self.endpoint = (endpoint or os.environ.get("ULTRON_LOCAL_AI_URL", "http://127.0.0.1:8080")).rstrip("/")
        parsed = urlparse(self.endpoint)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("Local AI endpoint must be an HTTP loopback address.")
        if parsed.port not in (None,) and not 1 <= parsed.port <= 65535:
            raise ValueError("Invalid local AI port.")
        self.timeout = max(2.0, min(float(timeout), 180.0))

    def _request(self, path: str, payload: dict | None = None) -> dict:
        url = self.endpoint + path
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(url, data=data, headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=self.timeout) as response:
            result = json.loads(response.read(2_000_000).decode("utf-8"))
        if not isinstance(result, dict):
            raise RuntimeError("Local model returned an invalid response.")
        return result

    def health_check(self) -> dict:
        try:
            result = self._request("/health")
            return {"ok": True, "runtime": "llama.cpp", "detail": result}
        except (OSError, URLError, HTTPError, ValueError, RuntimeError) as exc:
            return {"ok": False, "runtime": "llama.cpp", "reason": type(exc).__name__}

    def chat(self, message: str, system: str = "You are ULTRON PLUS, a helpful local assistant.", history: list[dict] | None = None) -> dict:
        if not isinstance(message, str) or not message.strip() or len(message) > 8000:
            raise ValueError("Message must contain 1–8000 characters.")
        if not isinstance(system, str) or len(system) > 2000:
            raise ValueError("System instruction is too long.")
        messages = [{"role": "system", "content": system}]
        for item in (history or [])[-12:]:
            if isinstance(item, dict) and item.get("role") in {"user", "assistant"} and isinstance(item.get("content"), str):
                messages.append({"role": item["role"], "content": item["content"][:4000]})
        messages.append({"role": "user", "content": message})
        result = self._request("/v1/chat/completions", {
            "model": "qwen-local",
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 512,
            "stream": False
        })
        choices = result.get("choices")
        if not isinstance(choices, list) or not choices:
            raise RuntimeError("Local model returned no answer.")
        content = choices[0].get("message", {}).get("content")
        if not isinstance(content, str):
            raise RuntimeError("Local model response had no text.")
        return {"answer": content, "model": "local-qwen", "local": True}
