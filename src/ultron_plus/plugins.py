"""Manifest-backed plugin catalog for ULTRON PLUS.

The catalog describes capabilities; it does not install or execute third-party code.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

REQUIRED = {"id", "name", "version", "category", "status", "capabilities",
            "permissions", "dependencies", "configuration_schema", "health_check"}

class PluginCatalog:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        self.plugins = raw.get("plugins", [])
        self.schema_version = raw.get("schema_version", "unknown")
        self._validate()

    def _validate(self) -> None:
        seen = set()
        for item in self.plugins:
            missing = REQUIRED - set(item)
            if missing:
                raise ValueError(f"Plugin manifest missing fields: {sorted(missing)}")
            if not item["id"] or item["id"] in seen:
                raise ValueError(f"Empty or duplicate plugin id: {item['id']!r}")
            seen.add(item["id"])
            if item["status"] not in {"specified", "available", "enabled", "disabled", "blocked"}:
                raise ValueError(f"Unsupported status for {item['id']}: {item['status']}")

    def list(self, category: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
        items = self.plugins
        if category:
            items = [p for p in items if p["category"] == category]
        if status:
            items = [p for p in items if p["status"] == status]
        return sorted(items, key=lambda p: (p["category"], p["name"].casefold()))

    def get(self, plugin_id: str) -> dict[str, Any]:
        for item in self.plugins:
            if item["id"] == plugin_id:
                return item
        raise KeyError(f"Unknown plugin: {plugin_id}")

def main() -> None:
    parser = argparse.ArgumentParser(prog="ultron-plugins")
    parser.add_argument("--catalog", default="config/plugin-catalog.json")
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list")
    listing.add_argument("--category")
    listing.add_argument("--status")
    detail = sub.add_parser("show")
    detail.add_argument("plugin_id")
    args = parser.parse_args()
    catalog = PluginCatalog(args.catalog)
    if args.command == "list":
        for p in catalog.list(args.category, args.status):
            print(f'{p["id"]:<27} {p["name"]} [{p["status"]}]')
        print(f"Total: {len(catalog.list(args.category, args.status))}")
    else:
        print(json.dumps(catalog.get(args.plugin_id), indent=2))

if __name__ == "__main__":
    main()
