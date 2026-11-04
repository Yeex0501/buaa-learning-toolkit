---
name: obsidian-course-vault
description: Build and maintain a semester-long Obsidian course vault with course overviews, lesson notes, concept pages, graph hubs, replay-sync trackers, and replay-to-note workflows. Use when Codex needs to manage course knowledge in Obsidian, especially when BUAA replay artifacts should become structured lesson notes rather than raw transcripts.
---

# Obsidian Course Vault

Use scripts for course structure, replay diagnosis, caching and tracker maintenance. The agent reads the sources, confirms alignment, writes learning prose and reviews content.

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

Use `--skip-buaa-sync` to work from existing extraction results. `final-lite` and `final-explained` prepare semantic packets for concise or detailed notes; legacy `final` uses the same packet preparation path. `draft` is for placeholders. Semantic modes produce `semantic_rebuild_input.json` and `semantic_rebuild_prompt.md`, not finished learning prose.

Consume the script's single `replay_diagnosis` consistently:

| Diagnosis | Handling |
| --- | --- |
| `waiting_transcript` | Keep a waiting entry for missing, empty or near-empty transcripts. |
| `partial_transcript` | Keep a diagnostic draft and record missing coverage. |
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
python scripts\review_final_note.py --note "<lesson-note.md>" --semantic-input "<semantic_rebuild_input.json>" --output-dir "<external-review-dir>"
```

The reviewer uses the generated prompt and records actual sources, images and review scope in `final_note_review_result.json`. Use an independent reviewer only when delegation is permitted; otherwise perform a separate pass without editing the note during review.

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
concepts: []
```

Use semantic completion values only for semantically rebuilt notes; publication still requires the current-byte gates. Include supported concept links in the body as well as metadata. Use `$...$` and `$$...$$` for mathematics, concise source-labelled time anchors, and `HH:MM:SS` after one hour. Chronological ranges must be ordered within the same source; cross-source comparisons use separate labels.

## Maintain course affairs

Write supported logistics under `## 课程事务`, with `### 作业`, `### 考试`, `### 课程安排` and `### 通知` as applicable. Existing `## 课堂事务` headings are also recognized. Preserve uncertain deadlines, assessment scope, grading weights and submission details under `待核对` until resolved.

Maintenance generates `.course-internal/affairs-candidates.md` for agent review. Condense the candidates into course-level `事务.md` and applicable `03-Admin/作业总表.md` or `03-Admin/考试与通知.md`. Include actionable requirements and concrete schedule changes; merge repeated notices and keep ordinary teaching content in lesson notes. Candidate extraction itself is not approval to publish affairs.

Preserve agent-reviewed affairs summaries. Refresh a course-level auto-generated placeholder only while it is unreviewed. Exclude waiting, partial, rejected and unfinished lessons from affairs rollups. Candidate files remain internal and are not linked from learning pages.

## Continue a batch or revise notes

- For an explicitly requested batch, reconcile existing materials, notes and matching certificates; skip future lessons and unchanged completed lessons.
- Prepare missing packets, process each eligible lesson through writing and review, and keep unresolved lessons pending while continuing the rest.
- Refresh course overviews and trackers after the batch or a necessary checkpoint. Grow concept pages only from stable, reviewed source content.
- When stronger materials arrive, list the lesson as a revision candidate in `回放同步.md`. Preserve the existing final note and user edits while reviewing the new evidence.

```powershell
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --skip-buaa-sync
python scripts\maintain_obsidian_course.py --vault-dir "<vault-dir>" --course-name "<course-name>" --rebuild-upgraded-replays --replay-note-mode final-explained
```

## Publish learning outputs

Course overviews, lesson and concept pages, `事务.md`, `章节完成度.md`, `已整理课次.md`, `待回看问题.md`, `回放同步.md`, `待整理回放.md` and reviewed Admin summaries are learning outputs. Keep them source-grounded and distinguish waiting items from completed notes.

Review packets and processing records belong outside the vault. Legacy `.course-internal`, `semantic_rebuild` and `final_note_review` paths are internal; public notes should link to learning content and readable source material. Follow current write permissions, preserve user edits, and verify the published version before updating completion state.

On Windows, use UTF-8 for text handling and PowerShell here-strings for inline Python.
