---
name: buaa-classroom-summarizer
description: Extract BUAA classroom replay artifacts and discover/download related BUAA SPOC course files by reusing local Chromium login sessions. Use for livingroom or coursedetail replay URLs, date-based lesson lookup, course transcripts, original PPT/PDF retrieval, and semantic lesson-note preparation.
---

# BUAA Classroom Summarizer

Use deterministic scripts for authentication, extraction, replay diagnosis, caching, and file retrieval. Let the agent handle course alignment, terminology correction, source comparison, and final prose.

## Route the task

- For classroom replay extraction, replay enumeration, transcript handling, semantic packets, note validation, reviewer gates, and final-note rules, read [references/replay-workflow.md](references/replay-workflow.md) completely before acting.
- For original PPT/PDF/document/video discovery or download from BUAA SPOC, read [references/spoc-course-files.md](references/spoc-course-files.md) completely before acting.
- For a task that combines a replay with SPOC materials, read both references.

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
