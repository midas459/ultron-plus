"""Reviewed local adapters for the M34 build. No network access is performed here."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from .local_ai import LocalQwenAdapter

class SQLiteCoreAdapter:
    def __init__(self, core):
        self.core = core

    def health_check(self) -> dict[str, Any]:
        if not self.core.db_path.is_file():
            return {"ok": False, "reason": "Core database is not initialized."}
        with self.core._db() as db:
            result = db.execute("PRAGMA quick_check").fetchone()[0]
        return {"ok": result == "ok", "database_check": result}

class ObsidianVaultAdapter:
    """Read-only Markdown vault adapter restricted to Termux home/shared storage."""
    MAX_NOTE_BYTES = 256 * 1024
    MAX_RESULTS = 200

    def __init__(self, config_getter, allowed_roots: list[Path] | None = None):
        self.config_getter = config_getter
        self.allowed_roots = allowed_roots

    def _root(self) -> Path:
        config = self.config_getter() or {}
        raw = config.get("vault_path")
        if not isinstance(raw, str) or not raw.strip():
            raise RuntimeError("Configure vault_path before using the Obsidian connector.")
        root = Path(raw).expanduser().resolve(strict=True)
        if not root.is_dir():
            raise RuntimeError("Configured Obsidian vault path is not a directory.")
        allowed = [Path.home().resolve()]
        shared = Path.home() / "storage" / "shared"
        if shared.exists():
            allowed.append(shared.resolve())
        if self.allowed_roots is not None:
            allowed = [Path(item).resolve() for item in self.allowed_roots]
        if not any(root == base or root.is_relative_to(base) for base in allowed):
            raise PermissionError("Vault must be inside Termux home or Termux shared storage.")
        return root

    def health_check(self) -> dict[str, Any]:
        try:
            root = self._root()
            count = sum(1 for path in root.rglob("*.md")
                        if path.is_file() and path.resolve().is_relative_to(root))
            return {"ok": True, "vault": str(root), "markdown_files": min(count, self.MAX_RESULTS)}
        except Exception as exc:
            return {"ok": False, "reason": str(exc)}

    def list_notes(self) -> list[dict[str, Any]]:
        root = self._root()
        result = []
        for path in sorted(root.rglob("*.md")):
            if not path.is_file() or not path.resolve().is_relative_to(root):
                continue
            result.append({"path": path.relative_to(root).as_posix(),
                           "size": path.stat().st_size})
            if len(result) >= self.MAX_RESULTS:
                break
        return result

    def read_note(self, relative_path: str) -> dict[str, str]:
        if not isinstance(relative_path, str) or not relative_path or len(relative_path) > 512:
            raise ValueError("A relative Markdown note path is required.")
        rel = Path(relative_path)
        if rel.is_absolute() or ".." in rel.parts or rel.suffix.lower() != ".md":
            raise ValueError("Only relative .md note paths are allowed.")
        root = self._root()
        target = (root / rel).resolve(strict=True)
        if not target.is_relative_to(root) or not target.is_file():
            raise PermissionError("Note path escapes the configured vault.")
        if target.stat().st_size > self.MAX_NOTE_BYTES:
            raise ValueError("Note exceeds the 256 KiB read limit.")
        return {"path": rel.as_posix(), "content": target.read_text(encoding="utf-8")}

    def search(self, query: str) -> list[dict[str, str]]:
        if not isinstance(query, str) or not query.strip() or len(query) > 160:
            raise ValueError("Search query must contain 1–160 characters.")
        needle = query.casefold()
        matches = []
        for item in self.list_notes():
            try:
                note = self.read_note(item["path"])
            except (OSError, UnicodeError, ValueError, PermissionError):
                continue
            index = note["content"].casefold().find(needle)
            if index >= 0:
                start = max(0, index - 80)
                matches.append({"path": item["path"],
                                "snippet": " ".join(note["content"][start:index + len(query) + 120].split())})
            if len(matches) >= 50:
                break
        return matches
