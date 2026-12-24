# Classroom Replay Workflow

Use this workflow for a BUAA `livingroom` replay or `coursedetail` course URL. Commands below run from the classroom skill directory.

## Extract materials

Single replay:

```powershell
python scripts\extract_buaa_classroom.py "<livingroom-url>" --output-dir "<output-dir>"
```

For a resumed course, inspect its configured course URL and saved replay URLs first. From a complete toolkit, use the root start.py with --course-dir to recover a candidate. Verify the inventory and prior lesson identity before reusing cached work. Run the inventory from a separate external directory until matched.

Course inventory, with optional extraction of available replays:

```powershell
python scripts\collect_buaa_course_replays.py "<coursedetail-url>" --output-dir "<output-dir>"
python scripts\collect_buaa_course_replays.py "<coursedetail-url>" --output-dir "<output-dir>" --extract-existing --skip-existing
```

A course URL permits inventory and extraction. Confirm the lessons to finalize unless the user has already requested batch processing. Reuse source-matched caches and semantic packets.

When session reuse fails, authenticate through the visible browser:

```powershell
python scripts\extract_buaa_classroom.py "<livingroom-url>" --output-dir "<output-dir>" --browser-runtime-auth --browser-channel auto
```

## Confirm course identity

Resolve the course title from classroom/SPOC metadata, saved course details or stable replay titles. Match the normalized title, academic term and enrolled offering before reusing a course folder. Preserve source URLs, `course_id` and replay `sub_id`; changes in teacher, classroom or `course_id` alone do not create a different course.

If the title remains unreliable, retain a provisional `course-<course_id>` identity and ask for confirmation before publishing into a titled course. Teacher names, schedules and nearby folders alone are insufficient evidence.

## Diagnose source readiness

Consume the extraction script's single `replay_diagnosis` throughout the workflow:

| Diagnosis | Action |
| --- | --- |
| `waiting_transcript` | Retain artifacts and a waiting entry; missing, empty and near-empty transcripts use this state. |
| `partial_transcript` | Keep a diagnostic draft and identify missing coverage. |
| `transcript_only` | Read the transcript and matching course context, then prepare semantic notes subject to the review gates. |

For missing or partial speech, locate the gaps, compare accessible audio tracks and use an available, authorized local transcription workflow to fill them. Keep provenance and timing for each segment. Recheck coverage and terminology, refresh the diagnosis against the reconciled transcript, and continue into writing when supported. If coverage is still insufficient, record the specific gaps and continue with other ready lessons.

Metadata, a schedule or a deck alone cannot establish a completed replay note. User-authorized courseware-only work must identify its source boundary separately. If a draft omits substantive parts of an available transcript, keep it `needs_review` until revised.

## Prepare and write a lesson

```powershell
python scripts\extract_buaa_classroom.py "<livingroom-url>" --output-dir "<output-dir>" --export-markdown-note --markdown-note-mode final-explained
```

Use `final-lite` for concise notes or `final-explained` for detailed notes. These modes and legacy `final` produce a semantic packet:

- `semantic_rebuild/semantic_rebuild_input.json`
- `semantic_rebuild/semantic_rebuild_prompt.md`

The packet indexes sources and time windows; the agent reads the full transcript and matching courseware before writing the final prose. Confirm lesson-level source policy and teaching modules using [teaching-profiles.md](../../obsidian-course-vault/references/teaching-profiles.md), then apply [lesson-authoring-and-review.md](../../obsidian-course-vault/references/lesson-authoring-and-review.md).

Reconstruct the actual concepts, reasoning, problems and operations. Preserve supported emphasis, assignments and assessment scope, and identify uncertain claims. Use concise source-labelled timestamps, `HH:MM:SS` beyond one hour, and `$...$` or `$$...$$` for mathematics. Readable notes follow the subject's reasoning; extraction diagnostics and coverage records remain in the external work directory.

Compare audio tracks for intelligibility independently of image selection. Use matching original PPT/PDF pages or the classroom PPT stream for slides, and teacher video for boards, handwritten changes and equipment. Explain the visible evidence in the corresponding text. Retain image provenance and originals when replacing figures.

For standalone output, use the established course folder and a descriptive lesson filename containing date and topic. If the destination already represents the course, place notes directly there. Keep replay artifacts in their extraction directories. For Obsidian publication, follow the companion [course-vault skill](../../obsidian-course-vault/SKILL.md).

## Validate and review

```powershell
python scripts\validate_final_note.py "<lesson-note.md>"
python scripts\review_final_note.py --note "<lesson-note.md>" --semantic-input "<semantic_rebuild_input.json>" --output-dir "<external-review-dir>"
```

Run a separate content-review pass using the generated review prompt. Delegate only when the active environment permits it; otherwise review in a separate pass without editing the note. Record actual sources, images, coverage and review scope in `final_note_review_result.json`.

Finalization requires all of the following:

- Source coverage and the note's substantive coverage are sufficient.
- The format validator passes for the current Markdown.
- Record page-by-page explanation order in `slide_pairing_check` and source-matched definitions, notation, directions and solution steps in `notation_method_check`. For each, provide `status`, `source`, and `evidence`. Use `not_applicable` only with a concrete source-based reason.
- Verify the completed review from this skill directory: `python ../obsidian-course-vault/scripts/verify_review.py --note "<lesson-note.md>" --review-dir "<external-review-dir>"`.
- The reviewer returns `decision=pass` and `finalization_allowed=true`.
- `reviewed_note_sha256` matches the current note and the review input's `note.sha256`.

Changes to the note invalidate its previous gate results. Reuse an unchanged note's matching certificate; editorial revisions may reuse source checks only through the baseline and difference-review requirements in the authoring reference. Inspect changed images even if their filenames stay the same.

Use `needs_revision` when the available sources can support a corrected note, or `reject` when the evidence or draft cannot support finalization. Preserve artifacts and unresolved items. A short discussion or logistics-only lesson may produce a short note when that matches the actual content; assessment details are required only when supported by the sources.

## Process a batch

1. Reconcile requested lessons with existing materials, notes and matching review certificates; skip future lessons and unchanged completed lessons.
2. Prepare missing packets and read each eligible lesson's full sources.
3. Write, validate and separately review each note; keep failures pending while continuing other eligible lessons.
4. Refresh the chronological course overview after the batch or a necessary checkpoint, counting only reviewed final notes.

## Review course affairs only

For a request limited to homework, exams, notices or schedule changes:

```powershell
python scripts\extract_buaa_classroom.py "<livingroom-url>" --output-dir "<output-dir>" --export-markdown-note --lightweight-teacher-review
```

This prepares short teacher-stream clips and `teacher_review.json`. Verify the relevant speech and mark the evidence confirmed before updating course affairs.

## Windows execution

Use UTF-8 for text processing. For inline Python in PowerShell, use a here-string piped to Python:

```powershell
@'
print("hello")
'@ | python -
```
