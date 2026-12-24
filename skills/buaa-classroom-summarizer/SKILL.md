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

Before writing or revising student-facing notes, read [lesson-authoring-and-review.md](../obsidian-course-vault/references/lesson-authoring-and-review.md) completely. Use numbered reasoning where it improves comprehension, reconstruct actual classroom operations from screen/audio evidence, and record the real source, editorial and visual review scope. Generated prompts carry these requirements into both writing and review.

## Reliable SPOC batch checks

For multi-course file inventories, use `scripts/spoc_batch.cjs` with external configuration and follow the SPOC reference. Verify authentication, complete pagination, individual downloads and vault publication separately.
