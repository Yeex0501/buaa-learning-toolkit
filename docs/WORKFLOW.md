# 使用指南

所有命令从仓库根目录执行。先按 README 安装环境，再替换示例中的课程 URL、名称、课次 ID 和本机路径。

## 1. 选择课程库与工作目录

```powershell
$python = '.\.venv\Scripts\python.exe'
$vault = '<Obsidian 库的绝对路径>'
$course = '<课堂平台上的课程名称>'
$courseUrl = '<coursedetail URL>'
$materials = Join-Path (Get-Location) 'work/course'
$review = Join-Path (Get-Location) 'work/review'
```

材料和审核目录须位于 Obsidian 库外。已有课程库可直接使用；新库可以通过以下命令创建目录与模板：

```powershell
& $python skills/obsidian-course-vault/scripts/init_obsidian_course_vault.py --obsidian-dir '<Obsidian 安装目录>' --vault-dir $vault
```

添加课程：

```powershell
& $python skills/obsidian-course-vault/scripts/add_course.py --vault-dir $vault --course-name $course
```

课程名称以平台元数据确认的标题为准。同名课程可以汇集多个课堂来源，来源 URL 和 course_id 仍保存在元数据中。

## 2. 获取课程回放

先列出课次：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/collect_buaa_course_replays.py $courseUrl --output-dir $materials
```

提取已有回放，并复用已下载的材料：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/collect_buaa_course_replays.py $courseUrl --output-dir $materials --extract-existing --skip-existing
```

课程级提取目录包含课次列表及 `lessons/` 下的各节材料，供课程库管理脚本读取。仅提取单节材料时，可以使用独立入口：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/extract_buaa_classroom.py '<livingroom URL>' --output-dir './work/lesson' --export-markdown-note --markdown-note-mode final-explained
```

单节入口生成的整理包可交给 AI 助手撰写笔记；课程级进度维护使用课程提取目录。

登录复用失败时，可在提取命令中添加 `--browser-runtime-auth --browser-channel auto`，并在打开的浏览器中登录。更多参数可用 `--help` 查看。

## 3. 按需获取原始课件

```powershell
& $python skills/buaa-classroom-summarizer/scripts/extract_buaa_spoc_files.py '<livingroom URL>' --output-dir './work/spoc' --download-extensions '.ppt,.pptx,.pdf'
```

工具根据课堂元数据推导 SPOC 课程文件入口。回放与 SPOC 使用独立会话。需要登录时，先完成 SPOC 首页的统一认证，再返回课件页面。

默认根据课堂转写整理笔记；指定课件主导模式时，AI 助手须读取原始课件，以课件组织章节与术语，并用转写核对实际授课内容和老师补充。

## 4. 为指定课次准备笔记整理包

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name $course --course-page-url $courseUrl --replay-output-dir $materials --draft-replay-sub-ids '<sub_id>' --replay-note-mode final-explained --skip-buaa-sync
```

`--skip-buaa-sync` 复用第 2 步的提取结果。需要重新同步平台状态时，可省略该参数。`final-lite` 适用于简明笔记，`final-explained` 适用于详细讲解。

让 AI 助手读取生成的 `semantic_rebuild_input.json`、整理提示及其引用的完整转写，结合已有课程笔记组织内容。笔记应包含：

- 可回放定位的课堂时间范围。
- 定义、公式、证明思路、例子或操作步骤等课程实质内容。
- 老师强调的重点及有来源支持的作业、考试和通知。
- Obsidian 概念链接和课程库要求的 frontmatter。

课程库笔记所需的 frontmatter、诊断状态与课程对齐规则见 [课程库技能说明](../skills/obsidian-course-vault/SKILL.md)。转写缺失的课次等待补充材料，不完整或覆盖不足的笔记保留为待核对。

## 5. 校验和内容审核

```powershell
$note = '<课次笔记的绝对路径>'
$packet = '<semantic_rebuild_input.json 的绝对路径>'
& $python skills/obsidian-course-vault/scripts/validate_final_note.py $note
& $python skills/obsidian-course-vault/scripts/review_final_note.py --note $note --semantic-input $packet --output-dir $review
```

AI 助手按生成的审核提示复核笔记，记录 `final_note_review_result.json`。通过的审核必须指向当前笔记的 SHA-256；笔记修改后重新校验和审核。

校验通过、内容审核允许定稿且语义整理完成的课次才能计入完成状态。审核包保持在课程库外。

## 6. 更新课程总览

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name $course --skip-buaa-sync
```

在 Obsidian 中检查课次笔记、课程总览、已整理课次、待整理回放与课程事务。作业、考试和通知应经过内容复核后汇总；已审核的事务摘要会在常规维护中保留。

## 常见问题

| 情况 | 处理方式 |
| --- | --- |
| 登录过期或 Cookie 复用失败 | 使用运行时浏览器登录，并确认账号可访问相应课程 |
| SPOC 页面显示空课程或“未发布” | 从 SPOC 首页完成统一认证，再返回课程文件页并检查课程标题和文件列表 |
| 转写为空 | 保留该课次的等待状态，待平台提供转写或补充有来源的材料 |
| 笔记没有计入已整理课次 | 检查 frontmatter、转写覆盖、校验结果及当前哈希对应的审核结果 |
| 修改技能后助手仍使用旧版本 | 确认助手读取的是修改后的 SKILL.md 和脚本路径 |

进一步的参数与内容规则见 [课堂技能说明](../skills/buaa-classroom-summarizer/SKILL.md) 和 [课程库技能说明](../skills/obsidian-course-vault/SKILL.md)。
