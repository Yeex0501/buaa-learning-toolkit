"""Offline, read-only toolkit preflight. Use Python 3.12 with -I -B."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
REPLAY = "skills/buaa-classroom-summarizer"
VAULT = "skills/obsidian-course-vault"
EXAM = "skills/open-book-exam-kit"
ENTRIES = [f"{name}/SKILL.md" for name in (REPLAY, VAULT)]
BUNDLE = "0132958ad7d204de36a82342eee23eb5b40816f76c35de399e8a7de01e8a3c1f"


def fingerprint(root):
    """Detect mixed copies across Git and ZIP checkouts, allowing CRLF conversions."""
    files = ["START.txt", "AGENTS.md", "README.md", "docs/WORKFLOW.md", "requirements.txt", *ENTRIES]
    files.append(f"{EXAM}/SKILL.md")
    for name in (REPLAY, VAULT, EXAM):
        files.extend([f"{name}/agents/openai.yaml", f"{name}/requirements.txt"])
        for folder in ("scripts", "references", "assets"):
            for path in (root / name / folder).glob("*"):
                if path.suffix.lower() in {".md", ".py", ".cjs", ".css", ".tex", ".json", ".txt"}:
                    files.append(path.relative_to(root).as_posix())
    digest = hashlib.sha256()
    for rel in sorted(files):
        path = root / rel
        if not path.resolve().is_relative_to(root):
            raise ValueError("external component")
        digest.update(rel.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def preflight(root, course=None, exam=False):
    try:
        actual = fingerprint(root)
    except (ValueError, OSError):
        return {"status": "incomplete_package", "action": "请重新解压完整工具包到独立目录。"}
    if actual != BUNDLE:
        return {"status": "version_mismatch", "action": "请核对同一版本的技能、脚本、模板和规范。"}
    if exam:
        return {
            "status": "package_ok", "bundle": actual[:12], "mode": "exam",
            "read": [str(root / "AGENTS.md"), str(root / EXAM / "SKILL.md")],
            "workflow": str(root / EXAM / "references/authoring.md"),
            "build_guide": str(root / EXAM / "references/printing.md"),
            "script": str(root / EXAM / "scripts/exam.py"),
            "materials": str(course) if course else None,
        }
    result = {
        "status": "package_ok", "bundle": actual[:12],
        "read": [str(root / path) for path in ["AGENTS.md", *ENTRIES]],
        "layout": ["00-课程总览.md", "课次/", "资料/"],
        "inventory_script": str(root / REPLAY / "scripts/collect_buaa_course_replays.py"),
        "workflow": str(root / VAULT / "references/course-workflow.md"),
        "review_script": str(root / VAULT / "scripts/verify_review.py"),
        "check_script": str(root / VAULT / "scripts/check_reading_layout.py"),
    }
    if course is None:
        return result
    try:
        config = json.loads((course / "course-config.json").read_text(encoding="utf-8-sig"))
        if not isinstance(config, dict):
            raise ValueError("invalid config")
    except (ValueError, OSError):
        result["course"] = {"status": "check_config"}
    else:
        helper = runpy.run_path(str(root / VAULT / "scripts/course_entry.py"))
        result["course"] = helper["course_candidate"](config)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exam", action="store_true", help="开卷考试资料（可直接使用本地材料）")
    parser.add_argument("--course-dir", type=Path, help="已有课程目录（包含 course-config.json）")
    args = parser.parse_args()
    report = preflight(ROOT, args.course_dir, args.exam)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["status"] != "package_ok":
        return 1
    if not args.exam and args.course_dir and report["course"]["status"] != "candidate":
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
