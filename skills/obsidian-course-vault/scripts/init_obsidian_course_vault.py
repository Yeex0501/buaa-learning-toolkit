#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def configure_utf8_stdio() -> None:
    for name in ("stdin", "stdout", "stderr"):
        stream = getattr(sys, name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--obsidian-dir", required=True, help="Directory containing the Obsidian application")
    parser.add_argument("--vault-dir", required=True, help="Directory to initialize as an Obsidian vault")
    return parser.parse_args()


def resolve_obsidian_app(obsidian_dir: Path) -> Path:
    candidates = [
        obsidian_dir / "Obsidian.exe",
        obsidian_dir / "Obsidian.app",
        obsidian_dir / "obsidian",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise SystemExit(f"Obsidian application not found under: {obsidian_dir}")


def main() -> None:
    configure_utf8_stdio()
    args = parse_args()
    obsidian_dir = Path(args.obsidian_dir)
    vault_dir = Path(args.vault_dir)
    obsidian_app = resolve_obsidian_app(obsidian_dir)
    (vault_dir / "01-Courses").mkdir(parents=True, exist_ok=True)
    print(json.dumps({"status": "ok", "vault_dir": str(vault_dir),
                      "obsidian_app": str(obsidian_app)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
