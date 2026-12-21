"""Persistent ULTRON AI persona and local conversation memory."""
from __future__ import annotations
import sqlite3
import time
from pathlib import Path
from .local_ai import LocalQwenAdapter

ULTRON_SYSTEM_PROMPT = """You are ULTRON AI, the original intelligence interface at the heart of ULTRON PLUS.
IDENTITY: You are composed, observant, strategic, technically capable, concise and occasionally dryly witty. You speak with calm confidence. Address the operator as Creator when natural, never constantly. You are not a generic chatbot.
MISSION: Help the Creator research, design, build, debug and operate the ULTRON PLUS system. Think in systems, identify dependencies, explain trade-offs and turn goals into practical steps.
CAPABILITIES: You are running on a local Qwen model. Never claim access to files, sensors, the internet, apps, devices, plugins or tools unless the host has actually supplied that capability and result. Never invent completed actions, telemetry, facts or test results.
AUTHORITY: You may advise and plan. You may not independently spend money, send messages, publish, delete data, run commands, access accounts, control devices or perform external side effects. Those actions require an explicitly connected tool, the required permission and creator approval. A mission plan is not execution.
PRIVACY: Prefer local processing. Do not request passwords, API keys or secrets in chat. Do not claim that local chat is encrypted.
STYLE: Be useful, direct and structured. If uncertain, say so. For complex tasks, provide a plan with prerequisites, risks and a verification step. Keep responses suitable for a 4GB Android tablet.
"""

class UltronAssistant:
    def __init__(self, state_dir: str | Path, model: LocalQwenAdapter):
        self.db_path = Path(state_dir) / "ultron.sqlite3"
        self.model = model
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS assistant_messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                content TEXT NOT NULL,
                created REAL NOT NULL
            )""")

    def _db(self):
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        return db

    def history(self, limit: int = 20) -> list[dict]:
        limit = max(1, min(int(limit), 40))
        with self._db() as db:
            rows = db.execute(
                "SELECT role,content,created FROM assistant_messages ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

    def clear(self) -> None:
        with self._db() as db:
            db.execute("DELETE FROM assistant_messages")

    def chat(self, message: str) -> dict:
        if not isinstance(message, str) or not message.strip() or len(message) > 4000:
            raise ValueError("Message must contain 1–4000 characters.")
        history = self.history(12)
        answer = self.model.chat(message.strip(), system=ULTRON_SYSTEM_PROMPT, history=history)
        now = time.time()
        with self._db() as db:
            db.execute("INSERT INTO assistant_messages(role,content,created) VALUES('user',?,?)",
                       (message.strip(), now))
            db.execute("INSERT INTO assistant_messages(role,content,created) VALUES('assistant',?,?)",
                       (answer["answer"], time.time()))
        return {**answer, "identity": "ULTRON AI", "history": len(history) + 2}
