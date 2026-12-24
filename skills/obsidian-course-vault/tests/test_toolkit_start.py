"""Exercise the same offline command a recipient runs after unpacking the toolkit."""
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
SAVED = "https://classroom.msa.buaa.edu.cn/livingroom?course_id=52&sub_id=77&tenant_code=21"


def invoke(root, course, expected=0):
    proc = subprocess.run(
        [sys.executable, "-I", "-B", str(root / "start.py"), "--course-dir", str(course)],
        cwd=course.parent, capture_output=True, encoding="utf-8",
    )
    assert proc.returncode == expected, (proc.stdout, proc.stderr)
    return json.loads(proc.stdout)


def test_disconnected_course(tmp_path):
    folder = tmp_path / "已有课程"
    folder.mkdir()
    config = folder / "course-config.json"
    data = {"course_page_url": "", "course_id": "52", "replay_urls": [SAVED + "&username=private"]}
    config.write_text(json.dumps(data), encoding="utf-8-sig")
    before = config.read_bytes()
    result = invoke(ROOT, folder)
    assert result["status"] == "package_ok"
    assert {Path(p).parent.name for p in result["read"][1:]} == {
        "obsidian-course-vault", "buaa-classroom-summarizer"}
    assert all(Path(p).is_file() and Path(p).is_relative_to(ROOT) for p in result["read"])
    workflow = Path(result["workflow"])
    assert workflow.is_file() and workflow.is_relative_to(ROOT)
    for entry in result["read"][1:]:
        links = re.findall(r"\]\(([^)]+)\)", Path(entry).read_text(encoding="utf-8"))
        assert workflow.resolve() in {(Path(entry).parent / link).resolve() for link in links}
    assert result["course"] == {
        "status": "candidate",
        "url": "https://classroom.msa.buaa.edu.cn/coursedetail?course_id=52&tenant_code=21"}
    assert "private" not in json.dumps(result)
    assert config.read_bytes() == before
    assert list(folder.iterdir()) == [config]


@pytest.mark.parametrize("data,status", [
    ({"course_id": "53", "replay_urls": [SAVED]}, "check_identity"),
    ({"replay_urls": [SAVED, SAVED.replace("=21", "=41")]}, "check_identity"),
    ({"replay_urls": [SAVED.replace(".cn/", ".cn.invalid/")]}, "need_source"),
    ({"replay_urls": [SAVED + "&course_id=46"]}, "need_source"),
    ({"course_page_url": 15}, "check_config"),
])
def test_ambiguous_sources(tmp_path, data, status):
    (tmp_path / "course-config.json").write_text(json.dumps(data), encoding="utf-8")
    assert invoke(ROOT, tmp_path, 2)["course"] == {"status": status}


def test_incomplete_or_mixed_copy(tmp_path):
    copy = tmp_path / "解压目录"
    copy.mkdir()
    for name in ["start.py", "START.txt", "AGENTS.md", "README.md", "requirements.txt"]:
        shutil.copyfile(ROOT / name, copy / name)
    shutil.copytree(ROOT / "docs", copy / "docs")
    assert invoke(copy, tmp_path, 1)["status"] == "incomplete_package"
    shutil.copytree(ROOT / "skills", copy / "skills", ignore=shutil.ignore_patterns("__pycache__", "tests"))
    assert invoke(copy, tmp_path, 2)["status"] == "package_ok"
    (copy / "skills/obsidian-course-vault/SKILL.md").write_text("different version", encoding="utf-8")
    assert invoke(copy, tmp_path, 1)["status"] == "version_mismatch"
