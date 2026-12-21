"""Persistent, default-deny plugin lifecycle manager for the M34 build."""
from __future__ import annotations
import hashlib, json, sqlite3, time, uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

SENSITIVE_KEYS = ("secret", "password", "token", "api_key", "apikey", "private_key", "credential")

def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

class PluginManager:
    """Manages metadata, grants and lifecycle state; never imports plugin code."""
    def __init__(self, state_dir: str | Path, manifests: list[dict[str, Any]],
                 audit: Callable[[str, str | None, dict[str, Any]], None] | None = None):
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.state_dir / "plugins.sqlite3"
        self.manifests = {item["id"]: item for item in manifests}
        self.adapters: dict[str, Any] = {}
        self.audit = audit or (lambda kind, plugin_id, payload: None)
        self._init_db()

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

    def _init_db(self):
        with self._db() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS plugin_state(
              plugin_id TEXT PRIMARY KEY, enabled INTEGER NOT NULL DEFAULT 0,
              config TEXT NOT NULL DEFAULT '{}', health_status TEXT NOT NULL DEFAULT 'not_checked',
              last_checked REAL, updated REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS permission_grants(
              plugin_id TEXT NOT NULL, permission TEXT NOT NULL, granted REAL NOT NULL,
              PRIMARY KEY(plugin_id, permission)
            );
            CREATE TABLE IF NOT EXISTS plugin_approvals(
              id TEXT PRIMARY KEY, plugin_id TEXT NOT NULL, action TEXT NOT NULL,
              action_hash TEXT NOT NULL, status TEXT NOT NULL, created REAL NOT NULL,
              resolved REAL
            );
            """)
            now = time.time()
            for plugin_id in self.manifests:
                db.execute("INSERT OR IGNORE INTO plugin_state(plugin_id,updated) VALUES(?,?)",
                           (plugin_id, now))

    def register_adapter(self, plugin_id: str, adapter: Any) -> None:
        if plugin_id not in self.manifests:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        if not callable(getattr(adapter, "health_check", None)):
            raise ValueError("Adapter must provide health_check().")
        self.adapters[plugin_id] = adapter
        self.audit("plugin.adapter_registered", plugin_id, {"adapter": type(adapter).__name__})

    def _state(self, plugin_id: str) -> dict[str, Any]:
        with self._db() as db:
            row = db.execute("SELECT * FROM plugin_state WHERE plugin_id=?", (plugin_id,)).fetchone()
            grants = db.execute("SELECT permission FROM permission_grants WHERE plugin_id=? ORDER BY permission",
                                (plugin_id,)).fetchall()
        if row is None:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        return {"enabled": bool(row["enabled"]), "config": json.loads(row["config"]),
                "health_status": row["health_status"], "last_checked": row["last_checked"],
                "updated": row["updated"], "granted_permissions": [r["permission"] for r in grants]}

    def list_plugins(self, query: str = "", category: str | None = None) -> list[dict[str, Any]]:
        q = query.casefold().strip()
        result = []
        for plugin_id, manifest in self.manifests.items():
            if category and manifest.get("category") != category:
                continue
            if q and q not in (manifest["name"] + " " + plugin_id + " " + manifest.get("category", "")).casefold():
                continue
            state = self._state(plugin_id)
            result.append({**manifest, "runtime": state,
                           "adapter_available": plugin_id in self.adapters})
        return sorted(result, key=lambda p: (p.get("category", ""), p["name"].casefold()))

    def get_plugin(self, plugin_id: str) -> dict[str, Any]:
        if plugin_id not in self.manifests:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        return {**self.manifests[plugin_id], "runtime": self._state(plugin_id),
                "adapter_available": plugin_id in self.adapters}

    def configure(self, plugin_id: str, config: dict[str, Any]) -> dict[str, Any]:
        if plugin_id not in self.manifests:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        if not isinstance(config, dict) or len(config) > 16:
            raise ValueError("Configuration must be an object with at most 16 entries.")
        for key, value in config.items():
            if not isinstance(key, str) or not key or len(key) > 64:
                raise ValueError("Configuration keys must be short strings.")
            if any(part in key.casefold() for part in SENSITIVE_KEYS):
                raise ValueError("Secrets must not be stored in plugin configuration; use protected environment settings.")
            if not isinstance(value, (str, int, float, bool, type(None))):
                raise ValueError("Only scalar configuration values are supported.")
            if isinstance(value, str) and len(value) > 512:
                raise ValueError("Configuration values are limited to 512 characters.")
        with self._db() as db:
            db.execute("UPDATE plugin_state SET config=?,updated=? WHERE plugin_id=?",
                       (_canonical(config), time.time(), plugin_id))
        self.audit("plugin.configured", plugin_id, {"keys": sorted(config)})
        return self.get_plugin(plugin_id)

    def grant_permission(self, plugin_id: str, permission: str) -> dict[str, Any]:
        manifest = self.manifests.get(plugin_id)
        if manifest is None:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        if permission not in manifest.get("permissions", []):
            raise ValueError("Permission is not declared by this plugin manifest.")
        with self._db() as db:
            db.execute("INSERT OR REPLACE INTO permission_grants VALUES(?,?,?)",
                       (plugin_id, permission, time.time()))
        self.audit("plugin.permission_granted", plugin_id, {"permission": permission})
        return self.get_plugin(plugin_id)

    def revoke_permission(self, plugin_id: str, permission: str) -> dict[str, Any]:
        if plugin_id not in self.manifests:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        with self._db() as db:
            db.execute("DELETE FROM permission_grants WHERE plugin_id=? AND permission=?",
                       (plugin_id, permission))
            rows = db.execute("SELECT permission FROM permission_grants WHERE plugin_id=?",
                              (plugin_id,)).fetchall()
            remaining = {row["permission"] for row in rows}
            required = set(self.manifests[plugin_id].get("permissions", []))
            if not required.issubset(remaining):
                db.execute("UPDATE plugin_state SET enabled=0,updated=? WHERE plugin_id=?",
                           (time.time(), plugin_id))
        self.audit("plugin.permission_revoked", plugin_id, {"permission": permission})
        return self.get_plugin(plugin_id)

    def health_check(self, plugin_id: str) -> dict[str, Any]:
        plugin = self.manifests.get(plugin_id)
        if plugin is None:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        adapter = self.adapters.get(plugin_id)
        if adapter is None:
            status, detail = "adapter_missing", "No reviewed adapter is registered."
        else:
            try:
                result = adapter.health_check()
                status = "healthy" if result is True or (isinstance(result, dict) and result.get("ok") is True) else "unhealthy"
                detail = result if isinstance(result, (str, int, float, bool, dict, list, type(None))) else str(result)
            except Exception as exc:
                status, detail = "unhealthy", type(exc).__name__
        with self._db() as db:
            db.execute("UPDATE plugin_state SET health_status=?,last_checked=?,updated=? WHERE plugin_id=?",
                       (status, time.time(), time.time(), plugin_id))
        self.audit("plugin.health_checked", plugin_id, {"status": status, "detail": detail})
        return {"plugin_id": plugin_id, "status": status, "detail": detail}

    def request_enable(self, plugin_id: str) -> dict[str, Any]:
        manifest = self.manifests.get(plugin_id)
        if manifest is None:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        if plugin_id not in self.adapters:
            raise RuntimeError("Cannot enable: no reviewed, tested adapter is registered.")
        health = self.health_check(plugin_id)
        if health["status"] != "healthy":
            raise RuntimeError("Cannot enable: adapter health check is not healthy.")
        state = self._state(plugin_id)
        required = set(manifest.get("permissions", []))
        missing = required - set(state["granted_permissions"])
        if missing:
            raise PermissionError("Grant required permissions first: " + ", ".join(sorted(missing)))
        sensitive = required.intersection({"network", "external_account", "write", "execute", "device_control"})
        if sensitive:
            action = {"plugin_id": plugin_id, "action": "enable", "permissions": sorted(required)}
            digest = hashlib.sha256(_canonical(action).encode()).hexdigest()
            approval_id = str(uuid.uuid4())
            with self._db() as db:
                db.execute("INSERT INTO plugin_approvals VALUES(?,?,?,?,?, ?,NULL)",
                           (approval_id, plugin_id, "enable", digest, "pending", time.time()))
            self.audit("plugin.enable_approval_requested", plugin_id,
                       {"approval_id": approval_id, "action_hash": digest})
            return {"status": "approval_required", "approval_id": approval_id, "action_hash": digest}
        with self._db() as db:
            db.execute("UPDATE plugin_state SET enabled=1,updated=? WHERE plugin_id=?",
                       (time.time(), plugin_id))
        self.audit("plugin.enabled", plugin_id, {"mode": "local"})
        return {"status": "enabled", "plugin": self.get_plugin(plugin_id)}

    def resolve_approval(self, approval_id: str, approve: bool) -> dict[str, Any]:
        with self._db() as db:
            row = db.execute("SELECT * FROM plugin_approvals WHERE id=?", (approval_id,)).fetchone()
        if row is None:
            raise KeyError("Approval not found.")
        if row["status"] != "pending":
            raise ValueError("Approval has already been resolved.")
        if approve:
            health = self.health_check(row["plugin_id"])
            if health["status"] != "healthy":
                raise PermissionError("Approval cannot activate an adapter that fails its health check.")
            manifest = self.manifests[row["plugin_id"]]
            state = self._state(row["plugin_id"])
            required = set(manifest.get("permissions", []))
            if row["plugin_id"] not in self.adapters or not required.issubset(set(state["granted_permissions"])):
                raise PermissionError("Approval cannot activate a plugin whose adapter or required permissions are no longer available.")
        status = "approved" if approve else "rejected"
        with self._db() as db:
            changed = db.execute("UPDATE plugin_approvals SET status=?,resolved=? WHERE id=? AND status='pending'",
                                 (status, time.time(), approval_id)).rowcount
            if changed != 1:
                raise ValueError("Approval has already been resolved.")
            if approve:
                db.execute("UPDATE plugin_state SET enabled=1,updated=? WHERE plugin_id=?",
                           (time.time(), row["plugin_id"]))
        self.audit("plugin.enable_approval_" + status, row["plugin_id"],
                   {"approval_id": approval_id, "action_hash": row["action_hash"]})
        return {"approval_id": approval_id, "status": status,
                "plugin": self.get_plugin(row["plugin_id"])}

    def disable(self, plugin_id: str) -> dict[str, Any]:
        if plugin_id not in self.manifests:
            raise KeyError(f"Unknown plugin: {plugin_id}")
        with self._db() as db:
            db.execute("UPDATE plugin_state SET enabled=0,updated=? WHERE plugin_id=?",
                       (time.time(), plugin_id))
        self.audit("plugin.disabled", plugin_id, {})
        return self.get_plugin(plugin_id)

    def list_approvals(self, status: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM plugin_approvals"
        args: tuple[Any, ...] = ()
        if status:
            query += " WHERE status=?"
            args = (status,)
        query += " ORDER BY created DESC"
        with self._db() as db:
            rows = db.execute(query, args).fetchall()
        return [dict(row) for row in rows]
