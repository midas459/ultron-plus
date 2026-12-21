"""Persistent ULTRON AI persona, memory and guarded tool orchestration."""
from __future__ import annotations
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any
from .local_ai import LocalQwenAdapter

ULTRON_SYSTEM_PROMPT = """You are ULTRON AI, the original intelligence interface at the heart of ULTRON PLUS.
IDENTITY: Composed, observant, strategic, technically capable, concise and occasionally dryly witty. Address the operator as Creator when natural.
MISSION: Help research, design, build, debug and operate ULTRON PLUS. Think in systems and give practical steps.
CAPABILITIES: You run on a local Qwen model. Never claim access to tools, files, sensors, internet, apps or devices unless the host supplied a real result. Never invent execution.
AUTHORITY: Advice and planning are allowed. Spending money, sending messages, publishing, deleting, running commands, accessing accounts and controlling devices require explicit connected tools, permissions and approval.
PRIVACY: Prefer local processing. Never request passwords, API keys or secrets. Do not claim local chat is encrypted.
STYLE: Direct, useful and honest. Keep responses suitable for a 4GB Android tablet.
"""

TOOL_PLANNER_PROMPT = """You are ULTRON's tool-selection controller. Decide whether the user's latest request needs one of the supplied tools.
Return ONLY one JSON object, no markdown:
{"action":"chat","message":"short user-facing response"}
or
{"action":"tool","tool_id":"EXACT_ID","arguments":{},"message":"brief explanation"}
Only select an exact tool from the supplied registry. Never invent tools or arguments. Use tools only when they materially help. If unsure, choose chat. Do not request approval yourself; the host handles it. A tool marked approval=true will be queued, not executed.
"""

class UltronAssistant:
    def __init__(self, state_dir: str | Path, model: LocalQwenAdapter, tools: Any | None = None):
        self.db_path = Path(state_dir) / "ultron.sqlite3"
        self.model = model
        self.tools = tools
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
            rows = db.execute("SELECT role,content,created FROM assistant_messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in reversed(rows)]

    def clear(self) -> None:
        with self._db() as db:
            db.execute("DELETE FROM assistant_messages")

    def _remember(self, user: str, answer: str) -> None:
        with self._db() as db:
            db.execute("INSERT INTO assistant_messages(role,content,created) VALUES('user',?,?)", (user, time.time()))
            db.execute("INSERT INTO assistant_messages(role,content,created) VALUES('assistant',?,?)", (answer, time.time()))

    def _plan(self, message: str, history: list[dict]) -> dict | None:
        if self.tools is None:
            return None
        registry = self.tools.list_tools()
        prompt = TOOL_PLANNER_PROMPT + "\nREGISTERED TOOLS:\n" + json.dumps(registry, ensure_ascii=False)
        try:
            raw = self.model.chat(message, system=prompt, history=history)["answer"]
            candidate = raw.strip()
            candidate = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", candidate)
            data = json.loads(candidate)
            if not isinstance(data, dict) or data.get("action") not in {"chat", "tool"}:
                return None
            return data
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            return None

    def chat(self, message: str) -> dict:
        if not isinstance(message, str) or not message.strip() or len(message) > 4000:
            raise ValueError("Message must contain 1–4000 characters.")
        message = message.strip()
        history = self.history(12)
        plan = self._plan(message, history)
        tool_event = None
        if plan and plan.get("action") == "tool":
            tool_id = plan.get("tool_id")
            arguments = plan.get("arguments", {})
            if not isinstance(tool_id, str) or not isinstance(arguments, dict):
                plan = None
            else:
                try:
                    tool_event = self.tools.invoke(tool_id, arguments)
                    if tool_event["status"] == "approval_required":
                        answer = "Creator approval is required before I execute that action. I have placed the exact request in the Tool Approval Inbox."
                    else:
                        context = ("The host executed this registered read-only tool. Treat the result as authoritative data; do not claim anything beyond it.\n"
                                   + json.dumps(tool_event, ensure_ascii=False))
                        answer = self.model.chat(message, system=ULTRON_SYSTEM_PROMPT + "\n\n" + context, history=history)["answer"]
                except (KeyError, ValueError, PermissionError) as exc:
                    answer = "I could not run that tool: " + str(exc)
        if not plan or plan.get("action") != "tool":
            answer = self.model.chat(message, system=ULTRON_SYSTEM_PROMPT, history=history)["answer"]
        self._remember(message, answer)
        result = {"answer": answer, "identity": "ULTRON AI", "history": len(history) + 2}
        if tool_event is not None:
            result["tool"] = tool_event
        return result
