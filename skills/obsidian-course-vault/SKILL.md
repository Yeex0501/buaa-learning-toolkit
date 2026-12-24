---
name: obsidian-course-vault
description: Prepare and maintain Obsidian course overviews, chronological lesson notes and source materials. Use for organizing a course vault, transforming BUAA replay evidence into lessons, or reviewing and publishing student-facing notes.
---

# Obsidian Course Vault

Use scripts for course structure, replay diagnosis, caching and lesson navigation. The agent reads the sources, confirms alignment, writes learning prose and reviews content.

## 课程整理主流程

受托整理或续写课堂笔记时，先完整阅读[从课堂到 Obsidian](references/course-workflow.md)。两个技能按这一份流程协作。按用户指定范围推进；已取得材料时直接接续缺少的环节。

1. 核对课次和已有进度，确认教学画像；沿时间对齐完整讲授、课件、板书和演示。
2. 通读全课后，按教师解决问题的先后组织 `## 1.`、`### 1.1`、`### 1.2`。逐页图文相随，保留原定义、原方法和推导依据。
3. 对照来源复核全文，核验最终版本，发布后从总览回读。默认阅读范围为课程总览、课次和资料，处理记录在库外。

从仓库使用时见根目录 [START.txt](../../START.txt)。下列脚本示例从本技能目录运行。

Before authoring or reviewing a lesson, read these references completely:

- [teaching-profiles.md](references/teaching-profiles.md): resolve the lesson's source policy, teacher/chapter scope and teaching modules.
- [lesson-authoring-and-review.md](references/lesson-authoring-and-review.md): reconstruct explanations and demonstrations, select images, and record evidence-scoped review.

Read the course's `course-config.json` and `teaching-profile.json` when present. Confirm unresolved classifications from actual materials and reassess when the teacher, chapter or format changes. Store the effective `teaching_profile` in the external semantic packet and use its checks during review.

## Select the course and directories

Match the normalized course title, academic term and enrolled offering before reusing a course folder. Preserve existing titles, user edits and source URLs. Changes in `course_id`, teacher or classroom alone do not split a confirmed course; a matching title alone does not merge different terms or offerings.

Use `course-<course_id>` provisionally if the title is unreliable, and confirm identity before publishing. Choose the vault root independently of the course folder. Keep extraction caches, semantic packets and review records outside the vault.

Commands below run from this skill directory; use absolute script paths elsewhere.

```powershell
python scripts\init_obsidian_course_vault.py --obsidian-dir "<obsidian-install-dir>" --vault-dir "<vault-dir>"
python scripts\add_course.py --vault-dir "<vault-dir>" --course-name "<course-name>"
```

Initialize only a requested new vault, and add a course only after checking existing directories.

## Sync and prepare a lesson

```powershell
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --course-page-url "<coursedetail-url>" --replay-output-dir "<replay-output-dir>"
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --draft-replay-sub-ids "<sub-id>" --replay-note-mode final-explained
```

Use `--skip-buaa-sync` to work from existing extraction results. `final-lite` and `final-explained` prepare semantic packets for concise or detailed notes; legacy `final` uses the same packet preparation path. `draft` also prepares a detailed external packet. Semantic modes produce `semantic_rebuild_input.json` and `semantic_rebuild_prompt.md`, not finished learning prose.

Consume the script's single `replay_diagnosis` consistently:

| Diagnosis | Handling |
| --- | --- |
| `waiting_transcript` | Check audio and the available local transcription workflow. Keep a waiting entry for unresolved gaps. |
| `partial_transcript` | Identify missing ranges and supplement from the clearest available audio. Recheck coverage before writing. |
| `transcript_only` | Read the available transcript and course context, then apply semantic writing and review gates. |

Check alignment against the confirmed course, current sources and recent course context. Record `match`, `weak_match` or `mismatch`. Administrative changes alone do not imply a content mismatch. Resolve weak evidence before publication; a mismatch remains a draft. Courseware-only reconstruction requires user authorization and an explicit source boundary.

## Write and review

1. Read the full transcript, semantic packet, matched courseware and relevant boards or demonstrations.
2. Write the lesson according to its effective teaching profile and authoring reference, preserving substantive content, source anchors and supported course affairs.
3. Validate the current Markdown and generate an external review packet.
4. Perform a separate content-review pass, then record its decision and the current note hash.
5. Count and index the lesson only after source coverage, semantic completion, validation and review all pass.

```powershell
python scripts\validate_final_note.py "<lesson-note.md>"
python scripts\review_final_note.py --note "<lesson-note.md>" --semantic-input "<semantic_rebuild_input.json>" --output-dir "<replay-output-dir>/lessons/<sub-id>/final_note_review"
```

Use the same external replay directory and one `lessons/<sub-id>/final_note_review/` per lesson for both review files. The reviewer uses the generated prompt and records actual sources, images and review scope in `final_note_review_result.json`. Use an independent reviewer only when delegation is permitted; otherwise perform a separate pass without editing the note during review.

After recording the review, run `python scripts/verify_review.py --note "<lesson-note.md>" --review-dir "<external-review-dir>"`. After publishing, verify the vault copy and run `python scripts/check_reading_layout.py --vault-dir "<vault-dir>" --course-dir "<course-dir>"`. Compare with the pre-publication layout for existing courses.

Passing requires `decision=pass`, `finalization_allowed=true`, and `reviewed_note_sha256` equal to both the current note hash and the review input's `note.sha256`. A changed note needs new validation and review. An unchanged note may reuse its matching certificate. Source-review reuse for editorial revisions follows the baseline evidence rules in the authoring reference; changed image content requires its own visual check.

Use `needs_revision` when sources support a correctable draft, and `reject` when the evidence or draft cannot support finalization. Validation failure or incomplete substantive coverage keeps the lesson `needs_review` and outside completion counts. Source-derived summaries and generated templates are not finished notes.

### Required replay-note metadata

Formal replay notes include these frontmatter fields:

```yaml
type: lesson
course: <confirmed-course>
title: <lesson-title>
date: <YYYY-MM-DD>
replay_sub_id: <sub-id>
source: buaa-replay-semantic-rebuild
replay_diagnosis: <script-diagnosis>
has_semantic_rebuild_packet: true
semantic_rebuild_completed: true
semantic_rebuild_status: completed
```

Use semantic completion values only for semantically rebuilt notes; publication still requires the current-byte gates. Link the course overview and relevant source material in context. Use `$...$` and `$$...$$` for mathematics, concise source-labelled time anchors, and `HH:MM:SS` after one hour. Chronological ranges must be ordered within the same source; cross-source comparisons use separate labels.

## Continue a batch or revise notes

- For an explicitly requested batch, reconcile existing materials, notes and matching certificates; skip future lessons and unchanged completed lessons.
- Prepare missing packets, process each eligible lesson through writing and review, and keep unresolved lessons pending while continuing the rest.
- For a vault with project-managed summary tables, use its own reconciliation and verification workflow instead of writing a second generated index. For a reading-layout vault, refresh the course overview after publication. Store new material alerts under the external replay directory in `reports/`. Preserve the current note and user edits while checking the new sources.

```powershell
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --skip-buaa-sync
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --rebuild-upgraded-replays --replay-note-mode final-explained
```

## Publish learning outputs

For an existing vault, preserve edits and custom navigation. Offer the optional [reading sidebar](assets/课程阅读.css) for legacy layouts only after explaining its scope; the user can enable it in Appearance.

Review packets and processing records belong outside the vault. Legacy `.course-internal`, `semantic_rebuild` and `final_note_review` paths are internal; public notes should link to learning content and readable source material. Follow current write permissions, preserve user edits, and verify the published version before updating completion state.

On Windows, use UTF-8 for text handling and PowerShell here-strings for inline Python.
