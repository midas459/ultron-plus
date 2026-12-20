"""Local mission core: standard library only; no network or paid providers."""
from __future__ import annotations
import hashlib, json, sqlite3, time, uuid
from pathlib import Path
from typing import Any

def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def hash_action(action: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(action).encode()).hexdigest()

class PolicyEngine:
    """Default-deny for side effects, network and uncertain/non-zero cost."""
    def evaluate(self, action: dict[str, Any], approval_hash: str | None = None) -> dict[str, str]:
        digest = hash_action(action)
        if action.get("authorized_scope") is not True:
            return {"status":"denied","reason":"Action is outside authorized scope.","action_hash":digest}
        if "cost" not in action or action["cost"] is None or action["cost"] not in (0,"0"):
            return {"status":"approval_required","reason":"Non-zero or unknown cost requires explicit approval.","action_hash":digest}
        if action.get("side_effect") is True:
            if approval_hash == digest:
                return {"status":"allowed","reason":"Exact action has a matching approval.","action_hash":digest}
            return {"status":"approval_required","reason":"External or consequential side effects require approval.","action_hash":digest}
        if action.get("network") is True:
            return {"status":"approval_required","reason":"Network access is disabled in this local vertical slice.","action_hash":digest}
        return {"status":"allowed","reason":"Local read-only action is within default policy.","action_hash":digest}

class UltronCore:
    def __init__(self, state_dir: str | Path):
        self.state_dir=Path(state_dir); self.state_dir.mkdir(parents=True,exist_ok=True)
        self.artifact_dir=self.state_dir/"artifacts"; self.artifact_dir.mkdir(exist_ok=True)
        self.db_path=self.state_dir/"ultron.sqlite3"; self.policy=PolicyEngine(); self._init_db()

    def _db(self):
        db=sqlite3.connect(self.db_path); db.row_factory=sqlite3.Row; return db

    def _init_db(self):
        with self._db() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS missions(id TEXT PRIMARY KEY,goal TEXT NOT NULL,status TEXT NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,artifact TEXT);
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT,event_id TEXT UNIQUE,event_type TEXT,mission_id TEXT,payload TEXT,prev_hash TEXT,event_hash TEXT,created REAL);
            """)

    def _audit(self, kind: str, mission_id: str | None, payload: dict[str,Any]):
        now=time.time()
        with self._db() as db:
            row=db.execute("SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            prev=row["event_hash"] if row else "0"*64
            eid=str(uuid.uuid4()); p=canonical_json(payload)
            body=canonical_json({"event_id":eid,"event_type":kind,"mission_id":mission_id,"payload":p,"prev_hash":prev,"created":now})
            digest=hashlib.sha256(body.encode()).hexdigest()
            db.execute("INSERT INTO events(event_id,event_type,mission_id,payload,prev_hash,event_hash,created) VALUES(?,?,?,?,?,?,?)",(eid,kind,mission_id,p,prev,digest,now))

    def create_mission(self, goal: str) -> dict[str,Any]:
        goal=goal.strip()
        if not goal: raise ValueError("Mission goal cannot be empty.")
        mid=str(uuid.uuid4()); now=time.time()
        with self._db() as db: db.execute("INSERT INTO missions VALUES(?,?,?,?,?,NULL)",(mid,goal,"ready",now,now))
        self._audit("mission.created",mid,{"goal":goal,"status":"ready"})
        return self.get_mission(mid)

    def get_mission(self, mid: str) -> dict[str,Any]:
        with self._db() as db: row=db.execute("SELECT * FROM missions WHERE id=?",(mid,)).fetchone()
        if row is None: raise KeyError(f"Mission not found: {mid}")
        return dict(row)

    @staticmethod
    def summarize(text: str, limit: int=3) -> str:
        cleaned=" ".join(text.split())
        if not cleaned: raise ValueError("Input text is empty.")
        parts=[p.strip() for p in cleaned.replace("! ",". ").replace("? ",". ").split(".") if p.strip()]
        return (". ".join(parts[:limit])+"." if parts else cleaned[:600])

    def run_summary(self, mid: str, document: str) -> dict[str,Any]:
        mission=self.get_mission(mid)
        if mission["status"] not in ("ready","paused"): raise ValueError(f"Cannot run mission from {mission['status']}.")
        action={"kind":"local_document_summary","mission_id":mid,"side_effect":False,"network":False,"cost":0,"authorized_scope":True}
        decision=self.policy.evaluate(action); self._audit("policy.decision",mid,decision)
        if decision["status"]!="allowed": raise PermissionError(decision["reason"])
        with self._db() as db: db.execute("UPDATE missions SET status='running',updated=? WHERE id=?",(time.time(),mid))
        self._audit("mission.started",mid,{"task":action["kind"]})
        try:
            summary=self.summarize(document); path=self.artifact_dir/f"{mid}.summary.txt"
            path.write_text(summary+"\n",encoding="utf-8")
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            with self._db() as db: db.execute("UPDATE missions SET status='completed',updated=?,artifact=? WHERE id=?",(time.time(),str(path),mid))
            self._audit("artifact.created",mid,{"path":str(path.relative_to(self.state_dir)),"sha256":digest})
            self._audit("mission.completed",mid,{"status":"completed"})
            return {"mission":self.get_mission(mid),"summary":summary}
        except Exception as exc:
            with self._db() as db: db.execute("UPDATE missions SET status='failed',updated=? WHERE id=?",(time.time(),mid))
            self._audit("mission.failed",mid,{"error_type":type(exc).__name__})
            raise

    def events(self) -> list[dict[str,Any]]:
        with self._db() as db: rows=db.execute("SELECT * FROM events ORDER BY seq").fetchall()
        return [dict(r) for r in rows]

    def verify_audit(self) -> bool:
        prev="0"*64
        for event in self.events():
            if event["prev_hash"]!=prev: return False
            body=canonical_json({"event_id":event["event_id"],"event_type":event["event_type"],"mission_id":event["mission_id"],"payload":event["payload"],"prev_hash":prev,"created":event["created"]})
            expected=hashlib.sha256(body.encode()).hexdigest()
            if expected!=event["event_hash"]: return False
            prev=expected
        return True
