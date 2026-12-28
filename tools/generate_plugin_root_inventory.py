#!/usr/bin/env python3
"""Generate the shipped plugin-root inventory from the source catalog and build."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOTS_PATH = ROOT / "dist" / "plugins"
PLUGIN_ROOT_INVENTORY_PATH = ROOT / "dist" / "plugin-roots.json"
CATALOG_PATH = ROOT / "src/plugin-definitions" / "catalog.json"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _require_nonblank_string(value: Any, *, path: Path, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: {field_name} must be a non-empty string")
    return value


def _scan_plugin_roots() -> list[dict[str, Any]]:
    roots: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    seen_plugin_roots: set[str] = set()
    plugin_dirs = sorted(p for p in PLUGIN_ROOTS_PATH.iterdir() if p.is_dir())
    for index, plugin_path in enumerate(plugin_dirs):
        manifest_path = plugin_path / ".codex-plugin" / "plugin.json"
        if not manifest_path.is_file():
            continue
        manifest = load_json(manifest_path)
        name = _require_nonblank_string(
            manifest.get("name"),
            path=manifest_path,
            field_name="name",
        )
        category = _require_nonblank_string(
            manifest.get("interface", {}).get("category"),
            path=manifest_path,
            field_name="interface.category",
        )
        plugin_root = f"dist/plugins/{plugin_path.name}"
        if name in seen_names:
            raise ValueError(f"{manifest_path}: duplicate active root name {name}")
        if plugin_root in seen_plugin_roots:
            raise ValueError(f"{manifest_path}: duplicate active plugin root {plugin_root}")
        seen_names.add(name)
        seen_plugin_roots.add(plugin_root)
        roots.append(
            {
                "order": index,
                "name": name,
                "category": category,
                "registry_path": f"./{plugin_root}",
                "plugin_root": plugin_root,
                "manifest_path": f"{plugin_root}/.codex-plugin/plugin.json",
                "enabled": True,
            }
        )
    return roots


def reconcile_plugin_root_inventory() -> list[dict[str, Any]]:
    scanned = _scan_plugin_roots()
    existing: dict[str, dict[str, Any]] = {}
    if CATALOG_PATH.exists():
        current = load_json(CATALOG_PATH)
        for root in current.get("roots", []):
            existing[root.get("name")] = root
    for root in scanned:
        if root["name"] in existing:
            old = existing[root["name"]]
            root["enabled"] = old.get("enabled", root["enabled"])
            root["order"] = old.get("order", root["order"])
        else:
            root["enabled"] = False

    enabled = sorted((r for r in scanned if r["enabled"]), key=lambda r: r["order"])
    disabled = sorted((r for r in scanned if not r["enabled"]), key=lambda r: r["order"])
    for i, root in enumerate(enabled):
        root["order"] = i
    for i, root in enumerate(disabled):
        root["order"] = len(enabled) + i
    return sorted(enabled + disabled, key=lambda r: r["order"])


def _render_inventory(roots: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "description": "Generated inventory for the active Codex marketplace plugin roots.",
        "roots": roots,
    }


def _write_inventory(path: Path, inventory: dict[str, Any]) -> None:
    path.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or validate the plugin-root inventory. (mixed)")
    parser.add_argument("--check", action="store_true", help="validate without writing")
    parser.add_argument("--apply", action="store_true", help="write the plugin-root inventory")
    args = parser.parse_args(argv)

    expected = _render_inventory(reconcile_plugin_root_inventory())
    if args.apply:
        _write_inventory(PLUGIN_ROOT_INVENTORY_PATH, expected)
        print(f"Wrote {PLUGIN_ROOT_INVENTORY_PATH.relative_to(ROOT)}")
        print("OK plugin root inventory: generated")
        return 0

    if not PLUGIN_ROOT_INVENTORY_PATH.exists():
        raise FileNotFoundError(PLUGIN_ROOT_INVENTORY_PATH)
    current = load_json(PLUGIN_ROOT_INVENTORY_PATH)
    if current != expected:
        raise ValueError(
            f"{PLUGIN_ROOT_INVENTORY_PATH.relative_to(ROOT)} is stale; "
            "run py -3.12 tools/generate_plugin_root_inventory.py --apply"
        )
    print(f"OK {PLUGIN_ROOT_INVENTORY_PATH.relative_to(ROOT)}")
    print("OK plugin root inventory: current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
