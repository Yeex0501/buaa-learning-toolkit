---
name: obsidian-course-vault
description: Prepare and maintain Obsidian course overviews, chronological lesson notes and source materials. Use for organizing a course vault, transforming BUAA replay evidence into lessons, or reviewing and publishing student-facing notes.
---

# Obsidian Course Vault

Use scripts for course structure, replay diagnosis, caching and lesson navigation. The agent reads the sources, confirms alignment, writes learning prose and reviews content.

## 使用指定的工具包

用户指定仓库链接或源码包时，按根目录 [START.txt](../../START.txt) 核对同一份包中的两个入口。读取本包中的参考并运行本包中的脚本。续接课程优先使用已确认的课堂来源；`start.py --course-dir` 返回的候选地址须先通过课程列表验证。仅安装了独立技能时，若用户指定了完整工具包，须先取得该包。

## 阅读版交付约定

- 新库的阅读入口为 `01-Courses/<课程>/00-课程总览.md`、`课次/`、`资料/`。课程总览按日期直达课堂正文。课程配置供脚本使用。管理状态、回看线索、转写、审核和进度清单保存在指定的库外工作目录。仅按用户明确指定的既有库约定维护其他页面。
- 正文按课堂实际时间顺序推进。先通读全课，再将连续讲同一问题的材料归在一起。完整讲授课用 `## 1. 具体主题`、`### 1.1 子问题`、`### 1.2 方法与依据`、`## 2. 下一主题`；标题点出对象和关系。并列条件分点，连续推导逐步写依据。
- 按实际讲授顺序配对每页图和解释，跳页、回讲也跟着老师走。沿用课堂定义、符号、参考方向和解题方法，展开相邻步骤的依据。复核时分别记录图文对应范围与原方法的来源。在复核结果中填写 `slide_pairing_check` 与 `notation_method_check` 的状态、来源定位和核对依据。填写后，从工具包根目录运行 `python skills/obsidian-course-vault/scripts/verify_review.py --note "<课次路径>" --review-dir "<本节库外复核目录>"`。
- 以教师实际讲解为准。概念在首次使用处解释；每张固定课件图或板书图下紧接对应讲解。保留课堂原题、实际解法、强调的边界及作业考试要求。学生应能沿着原课理解每一步。教师未解答的问题保留为原题。扩展例题、答案和自测须另获用户要求。
- 发布前核对新增文件清单与标题树，检查教师提出的问题能否在讲解处找到相应理由与结论。复用旧材料包时以本约定为准，重新生成写作与审核提示。
- **复习与查找**：首次出现的定义和条件写在本节。按教师实际举例写出选择依据、适用情形和易混区别；例题从原图、题干到每一步所用关系、单位、方向和检验。开卷课用可搜索的小标题、关键词和就近的同类比较；闭卷课给出能独立复述的完整表述，标明教师明确的重点和考试边界。考核方式按本课证据确认。
- 从仓库根目录执行：交付前运行 `python skills/obsidian-course-vault/scripts/check_reading_layout.py --vault-dir "<库根目录>" --course-dir "<课程绝对路径>"`，核对目录、总览链接、课次收录及正文结构。已有课程先运行一次以区分个人资料与本次生成项。新建课程的新增问题须先修正；保留旧文件和手动编辑。此检查仅覆盖结构，正文另做来源复核。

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
python scripts\review_final_note.py --note "<lesson-note.md>" --semantic-input "<semantic_rebuild_input.json>" --output-dir "<replay-output-dir>/lessons/<sub-id>/final_note_review"
```

Use the same external replay directory and one `lessons/<sub-id>/final_note_review/` per lesson for both review files. The reviewer uses the generated prompt and records actual sources, images and review scope in `final_note_review_result.json`. Use an independent reviewer only when delegation is permitted; otherwise perform a separate pass without editing the note during review.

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
