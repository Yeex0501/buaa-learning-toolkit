"""Read-only preflight and delivery check for a new or existing course."""
import argparse
import json
from pathlib import Path
import re
import sys

from validate_final_note import validate_markdown_text

MANAGEMENT = {"事务", "课程事务", "章节完成度", "已整理课次", "待回看问题", "回放同步", "回访同步", "待整理回放"}


def inspect(vault, folder):
    findings = []
    for entry in vault.iterdir():
        if entry.name.casefold() in {"02-concepts", "03-admin"}:
            findings.append(f"全库辅助目录：{entry.name}")
    for entry in folder.iterdir():
        if entry.name in {"概念", "课堂板书", "板书"} or entry.name in {f"{name}.md" for name in MANAGEMENT}:
            findings.append(f"课程辅助项：{entry.name}")
    overview = folder / "00-课程总览.md"
    if not overview.is_file():
        findings.append("缺少课程总览")
        index = ""
    else:
        index = overview.read_text(encoding="utf-8-sig")
    targets = re.findall(r"\[\[([^\]|#]+)", index)
    for target in targets:
        if target.lower().startswith(("02-concepts/", "03-admin/")) or target.split("/")[-1].removesuffix(".md") in MANAGEMENT:
            findings.append(f"总览辅助链接：{target}")
    lesson_dir = folder / "课次"
    if not lesson_dir.is_dir() or not (folder / "资料").is_dir():
        findings.append("检查课次和资料目录")
    if lesson_dir.is_dir():
        names = {target.split("/")[-1].removesuffix(".md") for target in targets}
        for note in lesson_dir.iterdir():
            if note.is_file() and note.name.endswith(".md"):
                if note.name[:-3] not in names:
                    findings.append(f"总览尚未收录：{note.name}")
                for issue in validate_markdown_text(note.read_text(encoding="utf-8-sig")):
                    findings.append(f"{note.name}：{issue}")
    return sorted(findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault-dir", type=Path, required=True)
    parser.add_argument("--course-dir", type=Path, required=True)
    args = parser.parse_args()
    vault = args.vault_dir.resolve()
    folder = args.course_dir.resolve()
    if not folder.is_dir() or not folder.is_relative_to(vault / "01-Courses"):
        parser.error("请选择目标库 01-Courses 内的课程目录")
    findings = inspect(vault, folder)
    print(json.dumps({"findings": findings}, ensure_ascii=False, indent=2))
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
