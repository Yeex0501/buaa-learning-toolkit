"""Exercise the installed CLI and both authoring paths using synthetic course data."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
REPLAY = SCRIPTS.parents[1] / "buaa-classroom-summarizer" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import maintain_obsidian_course as course


def cli(script, *args):
    command = [sys.executable, "-X", "utf8", str(SCRIPTS / (script + ".py")), *map(str, args)]
    return json.loads(subprocess.check_output(command, encoding="utf-8"))


def test_install_and_refresh(tmp_path):
    vault = tmp_path / "vault"
    output = tmp_path / "materials"
    (tmp_path / "Obsidian.exe").touch()
    cli("init_obsidian_course_vault", "--obsidian-dir", tmp_path, "--vault-dir", vault)
    common = ("--vault-dir", vault, "--course-name", "示例")
    cli("add_course", *common)
    args = (*common, "--skip-buaa-sync", "--replay-output-dir", output)
    folder = vault / "01-Courses" / "示例"
    assert {p.name for p in vault.iterdir()} == {"01-Courses"}
    overview = folder / "00-课程总览.md"
    overview.write_text("# 示例\n\n个人批注\n", encoding="utf-8")
    for day in [14, 7]:
        (folder / "课次" / f"2026-09-{day:02} 课堂.md").write_text("课堂记录", encoding="utf-8")
    note = folder / "课次" / "2026-09-21 实例.md"
    note.write_text("---\nreplay_sub_id: '31'\nsemantic_rebuild_completed: true\n---\n# 课例\n\n## 1. 输入\n\n### 1.1 参数\n\n描述输入条件。", encoding="utf-8")
    assert cli("maintain_obsidian_course", *args)["lesson_count"] == 2
    review = output / "lessons/31/final_note_review"
    review.mkdir(parents=True)
    digest = hashlib.sha256(note.read_bytes()).hexdigest()
    (review / "final_note_review_input.json").write_text(json.dumps(
        {"hard_gate": {"passed": True}, "note": {"sha256": digest}}))
    (review / "final_note_review_result.json").write_text(json.dumps(
        {"decision": "pass", "finalization_allowed": True, "reviewed_note_sha256": digest}))
    assert cli("maintain_obsidian_course", *args)["lesson_count"] == 3
    assert hashlib.sha256(note.read_bytes()).hexdigest() == digest
    text = overview.read_text(encoding="utf-8")
    assert "个人批注" in text and text.index("09-07") < text.index("09-14") < text.index("09-21")
    assert {p.name for p in folder.iterdir()} == {"课次", "资料", "00-课程总览.md", "course-config.json"}
    assert {p.name for p in vault.iterdir()} == {"01-Courses"}
    assert not cli("check_reading_layout", "--vault-dir", vault, "--course-dir", folder)["findings"]
    legacy = vault / "02-Concepts" / "用户自存.md"
    legacy.parent.mkdir()
    legacy.write_bytes(b"personal")
    cli("maintain_obsidian_course", *args)
    assert overview.read_text(encoding="utf-8") == text
    assert legacy.read_bytes() == b"personal"
    with pytest.raises(subprocess.CalledProcessError):
        cli("check_reading_layout", "--vault-dir", vault, "--course-dir", folder)
    note.write_bytes(note.read_bytes() + b"\nedit")
    assert cli("maintain_obsidian_course", *args)["lesson_count"] == 2
    edited = overview.read_bytes().replace(b"09-07", b"09-08")
    overview.write_bytes(edited)
    with pytest.raises(subprocess.CalledProcessError):
        cli("maintain_obsidian_course", *args)
    assert overview.read_bytes() == edited


def test_pending_and_cached_reports_are_external(tmp_path):
    folder = course.ensure_course_workspace(tmp_path / "vault", "示例")
    output = tmp_path / "materials"
    lesson = output / "lessons/15"
    lesson.mkdir(parents=True)
    config = {"replay_output_dir": str(output), "course_page_url": "https://example.invalid"}
    item = {"date": "2026-10-01", "sub_title": "导论", "sub_id": "15", "replay_ready": True, "livingroom_url": ""}
    with patch.object(course.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "test")):
        assert course.sync_buaa_replays(config, folder, [])["status"] == "error"
        (output / "lesson_index.json").write_text(json.dumps([item]))
        assert course.sync_buaa_replays(config, folder, [])["backlog_count"] == 1
    assert (output / "reports/回放同步.md").exists()
    (lesson / "metadata.json").write_text('{"duration": 7200}')
    for end, expected in [(0, "waiting_transcript"), (500, "partial_transcript"), (7200, "pending_semantic")]:
        (lesson / "transcript.json").write_text(json.dumps(
            [{"begin_sec": 0, "end_sec": end, "text": "课堂内容"}] if end else []))
        (lesson / "transcript.txt").write_text("课堂内容", encoding="utf-8")
        result = course.build_replay_note(config, "示例", folder, item, lesson, "draft")
        assert result["status"] == expected
    assert (lesson / "semantic_rebuild/semantic_rebuild_input.json").exists()
    assert not list(folder.rglob("*.md"))


@pytest.mark.parametrize("directory", [REPLAY, SCRIPTS])
def test_authoring_contract(directory):
    validate = runpy.run_path(str(directory / "validate_final_note.py"))["validate_markdown_text"]
    assert not validate("# 输入\n## 1. 问题\n### 1.1 条件\n![[图.png]]\n图中标出了输入端。\n### 1.2 结果\n输出发生改变。")
    for broken in ["## 一\n## 二\n## 三", "## 1. 条件\n### 1.1 已知量\n### 2.2 解法",
                   "![[图.png]]\n![[图2.png]]\n比较。", "![[原件.pdf#page=3]]", "## 课程事务",
                   "[[02-Concepts/示例/概念]]", "[[01-Courses/示例/待回看问题|查看]]"]:
        assert validate(broken), broken


def test_evidence_required_for_new_publications(tmp_path):
    note = tmp_path / "例题.md"
    note.write_text("---\nreplay_sub_id: '81'\nsemantic_rebuild_completed: true\n---\n"
                    "## 1. 回路电流\n### 1.1 选取正方向\n![[第8页.png]]\n以图中箭头为正方向。", encoding="utf-8")
    review = tmp_path / "lessons/81/final_note_review"
    review.mkdir(parents=True)
    cli("review_final_note", "--note", note, "--output-dir", review, "--json")
    args = ("--note", note, "--review-dir", review)
    result = review / "final_note_review_result.json"
    digest = hashlib.sha256(note.read_bytes()).hexdigest()
    record = {
        "decision": "pass", "finalization_allowed": True, "reviewed_note_sha256": digest,
        "review_scope": "回路电流整节", "source_checks": ["回放 04:10"], "image_checks": ["第8页"],
        "slide_pairing_check": {"status": "pass", "source": "第8页", "evidence": "图下解释箭头"},
        "notation_method_check": {"status": "pass", "source": "04:10", "evidence": "沿用图示正方向"},
    }

    def check(accept, **changes):
        result.write_text(json.dumps({**record, **changes}), encoding="utf-8")
        assert bool(course.reviewed_lessons(str(tmp_path), [{"path": str(note)}])) is accept
        if accept:
            assert cli("verify_review", *args)["verified"]
        else:
            with pytest.raises(subprocess.CalledProcessError):
                cli("verify_review", *args)

    check(True)
    check(False, slide_pairing_check=None)
    check(False, slide_pairing_check={**record["slide_pairing_check"], "evidence": " "})
    check(False, image_checks=[])
    check(False, image_checks=[], slide_pairing_check={
        "status": "not_applicable", "source": "04:10", "evidence": "图片仅为板书"})
    check(False, source_checks=[])
    check(False, required_revisions=["图文错位"])
    check(False, notation_method_check={"status": "needs_revision", "source": "04:10",
                                        "evidence": "答案相同，但用节点法代替课堂回路法"})
    check(False, notation_method_check={"status": "not_applicable", "source": "04:10"})
    check(False, reviewed_note_sha256="stale")
    note.write_bytes(note.read_bytes() + b"\n")
    check(False)


def test_oral_lesson_requires_explained_scope(tmp_path):
    from verify_review import review_issues
    note = tmp_path / "通知.md"
    note.write_text("课堂通知：周四下午考试。", encoding="utf-8")
    digest = hashlib.sha256(note.read_bytes()).hexdigest()
    packet = {"hard_gate": {"passed": True}, "note": {"sha256": digest}}
    result = {"decision": "pass", "finalization_allowed": True, "reviewed_note_sha256": digest}
    path = tmp_path / "final_note_review_input.json"
    response = tmp_path / "final_note_review_result.json"
    path.write_text(json.dumps(packet))
    response.write_text(json.dumps(result))
    assert review_issues(note, tmp_path)
    assert not review_issues(note, tmp_path, allow_legacy=True)
    packet["review_contract"] = "lesson-fidelity-v2"
    path.write_text(json.dumps(packet))
    assert review_issues(note, tmp_path, allow_legacy=True)
    result.update(review_scope="完整通知", source_checks=["录音 00:10—00:30"])
    for field, reason in [("slide_pairing_check", "只有口头通知，未使用课件"),
                          ("notation_method_check", "只通知时间，未涉及概念或计算")]:
        result[field] = {"status": "not_applicable", "source": "00:10—00:30", "evidence": reason}
    response.write_text(json.dumps(result))
    assert not review_issues(note, tmp_path)


def test_both_authoring_paths_carry_the_shared_course_workflow():
    workflow = (SCRIPTS.parent / "references/course-workflow.md").read_text(encoding="utf-8").strip()
    replay = runpy.run_path(str(REPLAY / "extract_buaa_classroom.py"))
    for builder in (course.build_semantic_rebuild_prompt, replay["build_semantic_rebuild_prompt"]):
        for mode in ("final-lite", "final-explained"):
            assert builder(mode).count(workflow) == 1
