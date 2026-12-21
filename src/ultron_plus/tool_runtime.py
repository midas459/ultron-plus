"""Allow-listed local tool runtime with exact-action approval for writes."""
from __future__ import annotations
import hashlib, json, sqlite3, time, uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

class ToolRuntime:
    """Only registered handlers can run; mutating tools require one-shot approval."""
    def __init__(self, state_dir: str | Path, core: Any):
        self.db_path = Path(state_dir) / "ultron.sqlite3"
        self.core = core
        self.handlers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
            "system.status": self._system_status,
            "missions.list": self._missions_list,
            "missions.create": self._missions_create,
        }
        self.descriptions = {
            "system.status": {"description": "Read local ULTRON status and audit integrity.", "permission": "local_read", "approval": False},
            "missions.list": {"description": "List recent local missions.", "permission": "local_read", "approval": False},
            "missions.create": {"description": "Create a local mission record.", "permission": "local_write", "approval": True},
        }
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tool_approvals(
                id TEXT PRIMARY KEY, tool_id TEXT NOT NULL, arguments TEXT NOT NULL,
                action_hash TEXT NOT NULL, status TEXT NOT NULL, created REAL NOT NULL,
                resolved REAL, result TEXT
            )""")

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def list_tools(self) -> list[dict[str, Any]]:
        return [{"id": key, **value} for key, value in self.descriptions.items()]

    def _system_status(self, args: dict[str, Any]) -> dict[str, Any]:
        return {"status": "online", "profile": "M34", "storage": "local", "audit_valid": self.core.verify_audit()}

    def _missions_list(self, args: dict[str, Any]) -> dict[str, Any]:
        with self._db() as db:
            rows = db.execute("SELECT id,goal,status,created,updated FROM missions ORDER BY created DESC LIMIT 20").fetchall()
        return {"missions": [dict(row) for row in rows]}

    def _missions_create(self, args: dict[str, Any]) -> dict[str, Any]:
        if set(args) != {"goal"}:
            raise ValueError("missions.create accepts only the goal argument.")
        goal = args.get("goal")
        if not isinstance(goal, str) or not goal.strip() or len(goal) > 500:
            raise ValueError("goal must contain 1–500 characters.")
        mission = self.core.create_mission(goal.strip())
        return {"id": mission["id"], "goal": mission["goal"], "status": mission["status"]}

    def invoke(self, tool_id: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if tool_id not in self.handlers:
            raise KeyError("Tool is not registered.")
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object.")
        if tool_id == "system.status" or tool_id == "missions.list":
            if arguments:
                raise ValueError("This read-only tool accepts no arguments.")
        if self.descriptions[tool_id]["approval"]:
            action = {"tool_id": tool_id, "arguments": arguments}
            digest = hashlib.sha256(_json(action).encode()).hexdigest()
            approval_id = str(uuid.uuid4())
            with self._db() as db:
                db.execute("INSERT INTO tool_approvals VALUES(?,?,?,?,?,?,NULL,NULL)",
                           (approval_id, tool_id, _json(arguments), digest, "pending", time.time()))
            self.core._audit("tool.approval_requested", None, {"approval_id": approval_id, "tool_id": tool_id, "action_hash": digest})
            return {"status": "approval_required", "approval_id": approval_id, "tool_id": tool_id, "action_hash": digest}
        result = self.handlers[tool_id](arguments)
        self.core._audit("tool.executed", None, {"tool_id": tool_id, "mode": "read_only"})
        return {"status": "completed", "tool_id": tool_id, "result": result}

    def list_approvals(self, status: str = "pending") -> list[dict[str, Any]]:
        with self._db() as db:
            rows = db.execute("SELECT id,tool_id,arguments,action_hash,status,created FROM tool_approvals WHERE status=? ORDER BY created DESC", (status,)).fetchall()
        return [dict(row) for row in rows]

    def resolve(self, approval_id: str, approve: bool) -> dict[str, Any]:
        if not isinstance(approve, bool):
            raise ValueError("approve must be a boolean.")
        with self._db() as db:
            row = db.execute("SELECT * FROM tool_approvals WHERE id=?", (approval_id,)).fetchone()
        if row is None:
            raise KeyError("Tool approval not found.")
        if row["status"] != "pending":
            raise ValueError("Tool approval has already been resolved.")
        result = None
        status = "rejected"
        if approve:
            arguments = json.loads(row["arguments"])
            action = {"tool_id": row["tool_id"], "arguments": arguments}
            digest = hashlib.sha256(_json(action).encode()).hexdigest()
            if digest != row["action_hash"]:
                raise PermissionError("Approval action integrity check failed.")
            with self._db() as db:
                changed = db.execute("UPDATE tool_approvals SET status='executing' WHERE id=? AND status='pending'",
                                     (approval_id,)).rowcount
            if changed != 1:
                raise ValueError("Tool approval has already been resolved.")
            try:
                result = self.handlers[row["tool_id"]](arguments)
                status = "approved"
            except Exception:
                with self._db() as db:
                    db.execute("UPDATE tool_approvals SET status='failed',resolved=? WHERE id=? AND status='executing'",
                               (time.time(), approval_id))
                raise
        with self._db() as db:
            changed = db.execute("UPDATE tool_approvals SET status=?,resolved=?,result=? WHERE id=? AND status=?",
                                 (status, time.time(), _json(result) if result is not None else None,
                                  approval_id, "executing" if approve else "pending")).rowcount
            if changed != 1:
                raise ValueError("Tool approval has already been resolved.")
        self.core._audit("tool.approval_" + status, None, {"approval_id": approval_id, "tool_id": row["tool_id"]})
        return {"approval_id": approval_id, "status": status, "result": result}
