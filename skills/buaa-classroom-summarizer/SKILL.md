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

The replay workflow is transcript-primary by default. If the user explicitly requests PPT-primary notes or the course config records a PPT-primary profile, the original SPOC PPT controls chapter order, terminology, hierarchy, and formal-note coverage. The transcript then confirms taught pages and adds teacher explanations, emphasis, assessment hints, and course affairs. Never claim a PPT-primary final note when the original PPT was not actually read.
