---
name: buaa-classroom-summarizer
description: Extract BUAA classroom replay artifacts and discover/download related BUAA SPOC course files by reusing local Chromium login sessions. Use for livingroom or coursedetail replay URLs, date-based lesson lookup, course transcripts, original PPT/PDF retrieval, and semantic lesson-note preparation.
---

# BUAA Classroom Summarizer

Use deterministic scripts for authentication, extraction, replay diagnosis, caching, and file retrieval. Let the agent handle course alignment, terminology correction, source comparison, and final prose.

## 课程整理主流程

受托整理或续写课堂笔记时，先完整阅读[从课堂到 Obsidian](../obsidian-course-vault/references/course-workflow.md)。两个技能按这一份流程协作。按用户指定范围推进；已取得材料时直接接续缺少的环节。

1. 核对课次和已有进度，确认教学画像；沿时间对齐完整讲授、课件、板书和演示。
2. 通读全课后，按教师解决问题的先后组织 `## 1.`、`### 1.1`、`### 1.2`。逐页图文相随，保留原定义、原方法和推导依据。
3. 对照来源复核全文，核验最终版本，发布后从总览回读。默认阅读范围为课程总览、课次和资料，处理记录在库外。

从仓库使用时见根目录 [START.txt](../../START.txt)。下列脚本示例从本技能目录运行。

## Route the task

- For classroom replay extraction, replay enumeration, transcript handling, semantic packets, note validation, reviewer gates, and final-note rules, read [references/replay-workflow.md](references/replay-workflow.md) completely before acting.
- For original PPT/PDF/document/video discovery or download from BUAA SPOC, read [references/spoc-course-files.md](references/spoc-course-files.md) completely before acting.
- For a task that combines a replay with SPOC materials, read both references.

## Batch and resource control

Follow the latest explicit resource preference. Normal mode imposes no additional CPU cap; quiet mode uses the locally configured low-load settings. A one-batch GPU permission is limited to that batch. Check process identity and progress before resuming, and run heavy transcription jobs sequentially. Keep completed source-matched caches; do not start a second worker for the same lesson.

Respect the user's current order of work. Track extraction, transcription, semantic review and publication separately. A completed process is not a completed lesson; reconcile pending entries against current notes and matching review certificates. During a vault write hold, keep downloads, drafts and reviews outside the vault, then compare current files with the saved baseline before publishing after explicit resumption.

## Main entry points

```powershell
python scripts\extract_buaa_classroom.py "<livingroom-url>" --output-dir "<output-dir>"
python scripts\collect_buaa_course_replays.py "<coursedetail-url>" --output-dir "<output-dir>"
python scripts\extract_buaa_spoc_files.py "<livingroom-url>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
python scripts\extract_buaa_spoc_files.py --day "<YYYY-MM-DD>" --course-title "<course-title>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
```

Do not ask for a SPOC course-files URL when classroom metadata can derive it. Use an explicit `--spoc-url` only when a course uses a nonstandard identifier or automatic discovery was tested and failed.

## Source priority

Before preparing or reviewing notes, read [teaching-profiles.md](../obsidian-course-vault/references/teaching-profiles.md) from the companion skill in full. Use the lesson's evidence-scoped source policy and teaching modules. Ordinary PPT-plus-explanation classes require both sources; lecture-led classes preserve the full spoken reasoning. Quantitative, algorithmic, mechanism, experimental, systems, research and discussion modules have distinct completeness checks. Reassess when the teacher, chapter or teaching format changes. Read the course's `teaching-profile.json` when available; unresolved classification requires source reading, not a guess from the course name.

Select audio by intelligibility after comparing available tracks; select slide images from matching original pages or the PPT stream. Teacher video is required for boards, handwriting and equipment. Missing original courseware is recorded without stopping supported audio work. Never claim to have read unavailable materials. Store the effective profile in the semantic packet and use it in final-note review.

Before writing or revising student-facing notes, read [lesson-authoring-and-review.md](../obsidian-course-vault/references/lesson-authoring-and-review.md) completely. Use numbered reasoning where it improves comprehension, reconstruct actual classroom operations from screen/audio evidence, and record the real source, editorial and visual review scope. Generated prompts carry these requirements into both writing and review.

## Reliable SPOC batch checks

For multi-course file inventories, use `scripts/spoc_batch.cjs` with external configuration and follow the SPOC reference. Verify authentication, complete pagination, individual downloads and vault publication separately.
