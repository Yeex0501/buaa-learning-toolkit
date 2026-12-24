"""Check a reviewer's evidence against the exact lesson bytes before indexing."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from validate_final_note import FIGURE_EMBED, validate_markdown_text

CONTRACT = "lesson-fidelity-v2"
CHECKS = ("slide_pairing_check", "notation_method_check")


def specific(value: object) -> bool:
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "-", "...", "…", "待填", "略", "无", "通过", "不适用", "ok", "pass", "todo", "n/a", "none", "not_applicable"
    }


def review_issues(note: Path, directory: Path, *, allow_legacy: bool = False) -> list[str]:
    try:
        data = note.read_bytes()
        packet, result = [
            json.loads((directory / f"final_note_review_{kind}.json").read_text(encoding="utf-8-sig"))
            for kind in ("input", "result")
        ]
        if not isinstance(packet, dict) or not isinstance(result, dict):
            return ["Expected review objects"]
        digest = hashlib.sha256(data).hexdigest()
        if not (packet["note"]["sha256"] == result["reviewed_note_sha256"] == digest):
            return ["Review hash differs from current note"]
        if (packet["hard_gate"]["passed"] is not True or result["decision"] != "pass"
                or result["finalization_allowed"] is not True):
            return ["Validation or review pending"]
        text = data.decode("utf-8-sig")
        issues = list(validate_markdown_text(text))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return [f"Invalid review files: {exc}"]

    for key in ("required_revisions", "unsupported_claims", "missing_supported_content"):
        if result.get(key, []) != []:
            issues.append(f"Unresolved: {key}")
    if allow_legacy and "review_contract" not in packet and not any(
        isinstance(result.get(field), dict) for field in CHECKS
    ):
        # Historical certificates used either text evidence or no per-item fields.
        return issues
    if packet.get("review_contract") != CONTRACT:
        issues.append("Generate a current review packet")
    if not specific(result.get("review_scope")):
        issues.append("Missing review_scope")
    for field in CHECKS:
        check = result.get(field)
        if not isinstance(check, dict) or check.get("status") not in ("pass", "not_applicable"):
            issues.append(f"Missing or pending: {field}")
            continue
        if not all(specific(check.get(key)) for key in ("source", "evidence")):
            issues.append(f"Provide source and evidence for {field}")
    slides = result.get("slide_pairing_check")
    slide_review = isinstance(slides, dict) and slides.get("status") == "pass"
    required = ["source_checks"]
    if slide_review or FIGURE_EMBED.search(text):
        required.append("image_checks")
    for field in required:
        entries = result.get(field)
        if not isinstance(entries, list) or not any(
            specific(entry) or (isinstance(entry, dict) and any(map(specific, entry.values())))
            for entry in entries
        ):
            issues.append(f"Missing {field}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--note", type=Path, required=True)
    parser.add_argument("--review-dir", type=Path, required=True)
    args = parser.parse_args()
    problems = review_issues(args.note, args.review_dir)
    print(json.dumps({"verified": not problems, "issues": problems}))
    raise SystemExit(1 if problems else 0)
