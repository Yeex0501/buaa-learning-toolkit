#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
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


def sanitize_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\\\|?*]+', "_", name.strip())
    return cleaned or "课程"


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault-dir", required=True)
    parser.add_argument("--course-name", required=True)
    return parser.parse_args()


def main() -> None:
    configure_utf8_stdio()
    args = parse_args()
    vault_dir = Path(args.vault_dir)
    course_name = sanitize_name(args.course_name)
    course_dir = vault_dir / "01-Courses" / course_name
    for folder in ("课次", "资料"):
        (course_dir / folder).mkdir(parents=True, exist_ok=True)
    write_text(course_dir / "00-课程总览.md", f"# {course_name}\n")

    config = {
        "course_name": course_name,
        "course_page_url": "",
        "student": "",
        "replay_output_dir": "",
        "ignored_replay_dates": [],
        "ignored_replay_sub_ids": [],
    }

    write_text(course_dir / "course-config.json", json.dumps(config, ensure_ascii=False, indent=2))

    print(
        json.dumps(
            {
                "status": "ok",
                "course_dir": str(course_dir),
                "config_path": str(course_dir / "course-config.json"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
