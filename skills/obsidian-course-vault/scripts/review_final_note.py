#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
from validate_final_note import validate_markdown_text


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_vault_root(path: Path) -> Path | None:
    for candidate in [path, *path.parents]:
        if (candidate / ".obsidian").exists() or (candidate / "01-Courses").is_dir():
            return candidate
    return None


def path_is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def safe_path_part(value: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", value).strip(" ._")
    return cleaned or "unnamed"


def default_output_dir(note_path: Path) -> Path:
    vault_root = find_vault_root(note_path)
    if not vault_root:
        return note_path.parent / "final_note_review"
    try:
        relative_parent = note_path.parent.relative_to(vault_root)
    except ValueError:
        relative_parent = Path()
    vault_key = safe_path_part(vault_root.name)
    note_key = safe_path_part(note_path.stem)
    parent_key = hashlib.sha256(str(note_path.parent.resolve()).encode("utf-8")).hexdigest()[:12]
    return Path.home() / ".codex" / "course-vault-work" / "final_note_review" / vault_key / relative_parent / f"{note_key}-{parent_key}"


def infer_transcript_path(explicit: str, semantic_packet: dict[str, Any]) -> str:
    if explicit:
        return explicit
    references = semantic_packet.get("references", {})
    if isinstance(references, dict):
        transcript = str(references.get("transcript") or "").strip()
        if transcript:
            return transcript
    return ""


def transcript_stats(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False, "char_count": 0, "line_count": 0}
    text = path.read_text(encoding="utf-8", errors="replace")
    return {
        "exists": True,
        "char_count": len(text),
        "line_count": len([line for line in text.splitlines() if line.strip()]),
        "sha256": sha256_file(path),
    }


def build_review_prompt() -> str:
    return "\n".join(
        [
            "# Final Note Reviewer Prompt",
            "",
            "你是独立 reviewer，只负责审查当前课次 Markdown 是否可以成为正式成品，不负责润色或改写正文。",
            "",
            "请读取 `final_note_review_input.json`，并至少打开其中的：",
            "",
            "- `note.path`：当前待审 Markdown。",
            "- `transcript.path`：完整课程转写。",
            "- `semantic_input.path`：语义重建输入包。",
            "- `teaching_profile`：本节已确认的资料关系、教学模块、教师及章节范围；未确认时先核对来源，不凭课程名套用。",
            "",
            "审查原则：",
            "",
            "- 审查必须针对 `note.sha256` 对应的当前文件内容；只要 Markdown 被修改，旧审查结论失效。",
            "- 阅读配套课程库skill的lesson-authoring-and-review.md，明确本轮来源复核、表达与逻辑复核、图像复核和自动检查的实际范围。",
            "- 新课和实质内容修订对照完整来源。表达修订只有在保留修订前全文与通过记录、核对基线哈希、确认来源和图像未变化、逐项检查全部差异及当前全文后，才能复用来源核验。",
            "- 复用时填写baseline_review和changed_content_check；旧证书只证明旧字节，不能改写其哈希。缺有效基线或有未核对实质变化时回到来源复核。",
            "- source_checks记录实际读取的路径、哈希及覆盖范围；image_checks记录实际看过的图片和范围。完整转写阅读不等于完整音频回听，文件存在不等于视觉检查。",
            "- 如果 `hard_gate.passed=false`，不能给 `pass`，必须先修正硬门槛问题。",
            "- 缺少作业、考试、提交方式、成绩占比等信息本身不是失败；只有 transcript 出现相关信号而笔记漏掉、写错或瞎编，才算问题。",
            "- 如果 transcript 显示提前下课、自主做题、课堂展示、讨论或事务课，笔记可以短，但必须忠实反映课堂实际发生了什么。",
            "- 若课堂来源缺失或截断且笔记声称覆盖完整课堂，应给 `reject` 或 `needs_revision`。用户授权的课件重建须单列来源和范围，按该范围审查。",
            "- 判断重点是：笔记是否按已确认画像完整重建实际讲授及相关课件内容，并保留来源边界。",
            "",
            "必须检查：",
            "",
            "- 覆盖度：是否覆盖主要时间区间，是否只写了前半段却假装完整。",
            "- 理解链：多步推导与操作是否用适当序号解释每步依据；条件、定义、公式和前后因果是否完整；课前复习板书是否衔接本节问题。",
            "- 演示重建：核对真实操作顺序、起始环境、命令/点击、参数、输入输出、成功标准和纠错；屏幕证据、教师示例与学生任务是否区分。",
            "- 图像内容：匹配原页或PPT流与本题内容；板书及器材看教师画面；记录图片内容哈希，不能用有效链接数代替视觉复核。",
            "- 语义质量：是否真正重建课程内容，而不是泛化总结或转写切片。",
            "- 课程领域表达：是否按课程类型写出足够具体的对象、论点、公式、案例、系统、政策、实验或任务。",
            "- 课堂事务：如果 transcript 提到作业、考试、截止、提交、占比、阅读要求，笔记是否保留高置信度信息并把不确定项就地注明。",
            "- 教师强调：如果老师反复强调重点、易错点、考试点、定理、公式、定义或例子，笔记是否捕捉。",
            "- 事实支持：每项结论是否有课堂语音、匹配课件或明确标注的补充来源；来源归属是否准确。",
            "- 逐页图文必检：每个正文PPT页是否位于主题大标题下，图后紧接该页讲解，题干与解法对应，顺序符合实际讲授；填写slide_pairing_check，无PPT时说明范围与原因。",
            "- 课堂定义与方法必检：对照语音、匹配课件和板书检查定义、符号、上下标、方向和解题顺序。步骤细化只能展开老师已有方法；自行增加定义、辅助参数、假设或替换解法须needs_revision，不能以数学正确或标为补充通过；填写notation_method_check及来源。",
            "- 学生回查：用课首提问定位实际回答、推理和限制；前课回顾核对原段，区分课堂留问。只读标题能否还原问题顺序？只读正文能否解释关键转折？把发现写入 readability_check。",
            "- 课堂推进：按时间逐段核对问题、条件、推理与结论；从小标题能否看出每一步的目的？自编例题、自测解析或无依据的跨段重排均须退修。",
            "- 图文对应：每张固定图紧跟对应讲解，概念和板书就地解释；核对课程总览、课次、资料三类阅读内容与库外记录的边界。",
            "- 模块验收：数理课检查完整题面、符号单位、原图和逐步解法；算法查输入输出与每轮更新；机制查因果与条件；实验查步骤、参数、路径、预期结果和安全；案例查设计、证据及边界。",
            "- 双源覆盖：课件和教师讲解分别核对，说明未讲课件范围，另行请求的拓展单独提供；教师明确的不考、重点、了解保持原范围。",
            "- 学习可读性：短句表达完整前因后果；必要来源简短，处理时间线和技术日志不进正文；课件图优先原页或PPT流。",
            "",
            "请只输出 JSON，不要输出 Markdown 解释：",
            "",
            "```json",
            "{",
            '  "decision": "pass | needs_revision | reject",',
            '  "finalization_allowed": false,',
            '  "reviewed_note_sha256": "",',
            '  "review_scope": "",',
            '  "source_checks": [],',
            '  "image_checks": [],',
            '  "slide_pairing_check": {"status": "", "source": "", "evidence": ""},',
            '  "notation_method_check": {"status": "", "source": "", "evidence": ""},',
            '  "baseline_review": null,',
            '  "changed_content_check": "",',
            '  "readability_check": "",',
            '  "demonstration_check": "",',
            '  "coverage_check": "",',
            '  "semantic_quality_check": "",',
            '  "domain_specific_check": "",',
            '  "teaching_profile_check": "",',
            '  "affairs_check": "",',
            '  "teacher_emphasis_check": "",',
            '  "unsupported_claims": [],',
            '  "missing_supported_content": [],',
            '  "reading_layout_check": "",',
            '  "required_revisions": [],',
            '  "reason": ""',
            "}",
            "```",
            "",
            "这两项的 status 分别选 pass、needs_revision 或 not_applicable；source 写具体材料与定位，evidence 写实际对应关系、差异或不适用原因。回讲及跨页推导须列清页序、符号和步骤依据。任一项需退修或缺依据，整篇退修。",
            "请填写 review_scope 和非空的 source_checks；有任何正文配图（含板书）或逐页图文通过时，须在 image_checks 中列出实查范围。任何待修项都应列入 required_revisions。",
            "`finalization_allowed` 只能在 `decision=pass`、硬门槛通过、且 `reviewed_note_sha256` 等于输入包里的 `note.sha256` 时为 `true`。",
            "还须满足实际来源复核或上述完整的来源基线复用条件。只有文字筛查、自动校验或图像局部检查时，不得将结论扩展为整课来源通过。",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--note", required=True, help="Current final-note Markdown to review")
    parser.add_argument("--transcript", default="", help="Full transcript path. Defaults to semantic input references.transcript")
    parser.add_argument("--semantic-input", default="", help="semantic_rebuild_input.json path")
    parser.add_argument("--output-dir", default="", help="Review packet directory. Defaults outside an Obsidian vault when --note is inside one")
    parser.add_argument("--json", action="store_true", help="Print machine-readable result")
    args = parser.parse_args()

    note_path = Path(args.note).resolve()
    if not note_path.exists():
        raise SystemExit(f"note not found: {note_path}")

    semantic_path = Path(args.semantic_input).resolve() if args.semantic_input else Path()
    semantic_packet = read_json(semantic_path) if args.semantic_input else {}
    transcript_raw = infer_transcript_path(args.transcript, semantic_packet)
    transcript_path = Path(transcript_raw).resolve() if transcript_raw else Path()
    vault_root = find_vault_root(note_path)
    output_dir = Path(args.output_dir).resolve() if args.output_dir else default_output_dir(note_path).resolve()
    if vault_root and path_is_relative_to(output_dir, vault_root):
        raise SystemExit(f"review output must be outside the Obsidian vault: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    note_text = note_path.read_text(encoding="utf-8", errors="replace")
    hard_gate_issues = validate_markdown_text(note_text)
    review_input = {
        "review_contract": "lesson-fidelity-v2",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "note": {
            "path": str(note_path),
            "sha256": sha256_file(note_path),
            "char_count": len(note_text),
        },
        "transcript": {
            "path": str(transcript_path) if transcript_raw else "",
            **(transcript_stats(transcript_path) if transcript_raw else {"exists": False, "char_count": 0, "line_count": 0}),
        },
        "semantic_input": {
            "path": str(semantic_path) if args.semantic_input else "",
            "exists": bool(args.semantic_input and semantic_path.exists()),
            "sha256": sha256_file(semantic_path) if args.semantic_input and semantic_path.exists() else "",
        },
        "hard_gate": {
            "passed": not hard_gate_issues,
            "issues": hard_gate_issues,
        },
        "teaching_profile": semantic_packet.get("teaching_profile", {"status": "needs_confirmation", "modules": []}),
        "semantic_metadata": {
            "mode": semantic_packet.get("mode", ""),
            "course_title": semantic_packet.get("course_title", semantic_packet.get("course_name", "")),
            "lesson_title": semantic_packet.get("lesson_title", ""),
            "replay_diagnosis": semantic_packet.get("replay_diagnosis", {}),
            "constraints": semantic_packet.get("constraints", {}),
        },
        "finalization_rule": (
            "Only the current note file may be finalized after transcript coverage passes, "
            "hard_gate.passed=true, reviewer decision=pass, finalization_allowed=true, "
            "both slide_pairing_check and notation_method_check supported by evidence, and reviewed_note_sha256 equals note.sha256. Any edit invalidates this review."
        ),
    }

    input_path = output_dir / "final_note_review_input.json"
    prompt_path = output_dir / "final_note_review_prompt.md"
    input_path.write_text(json.dumps(review_input, ensure_ascii=False, indent=2), encoding="utf-8")
    prompt_path.write_text(build_review_prompt(), encoding="utf-8")

    result = {
        "status": "review_packet_created",
        "review_input": str(input_path),
        "review_prompt": str(prompt_path),
        "hard_gate_passed": not hard_gate_issues,
        "note_sha256": review_input["note"]["sha256"],
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Review packet: {input_path}")
        print(f"Reviewer prompt: {prompt_path}")
        print(f"Hard gate passed: {str(not hard_gate_issues).lower()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
