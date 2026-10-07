# 从课堂资料到 Obsidian 笔记

以下命令从仓库根目录执行。使用自己可访问的课堂 URL，并选择实际课程名称。

## 1. 建立环境和库目录

```powershell
$python = '.\.venv\Scripts\python.exe'
$vault = 'D:\Obsidian课程库'
$materials = 'E:\Github\buaa-learning-toolkit\work\course'
```

已有 Obsidian 库直接复用。新建库时，执行初始化命令，并将 Obsidian 的实际安装目录传给 `--obsidian-dir`：

```powershell
& $python skills/obsidian-course-vault/scripts/init_obsidian_course_vault.py --obsidian-dir '<Obsidian安装目录>' --vault-dir $vault
& $python skills/obsidian-course-vault/scripts/add_course.py --vault-dir $vault --course-name '<课程名称>'
```

## 2. 提取课堂资料

单节回放：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/extract_buaa_classroom.py '<livingroom URL>' --output-dir $materials
```

课程回放列表：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/collect_buaa_course_replays.py '<coursedetail URL>' --output-dir $materials
```

按需获取课件：

```powershell
& $python skills/buaa-classroom-summarizer/scripts/extract_buaa_spoc_files.py '<livingroom URL>' --output-dir $materials --download-extensions '.ppt,.pptx,.pdf'
```

SPOC 与课堂回放登录会话分别维护。登录过期时在浏览器内登录。重用已有提取材料可以避免重复下载。

## 3. 准备课程笔记整理包

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name '<课程名称>' --course-page-url '<coursedetail URL>' --replay-output-dir $materials --draft-replay-sub-ids '<sub_id>' --replay-note-mode final-explained
```

读取生成的 `semantic_rebuild_input.json` 和整理提示，同时完整阅读其指向的转写。根据课程上下文撰写笔记，保留可定位的课堂时间范围、重要定义与公式、老师强调的内容和有来源支持的课程事务。

空转写保留为等待材料；不完整转写按诊断结果处理。课件主导模式须实际阅读原始课件，详见两个技能的工作流说明。

## 4. 校验和内容审核

```powershell
$note = '<课次笔记.md的绝对路径>'
$packet = '<semantic_rebuild_input.json的绝对路径>'
$review = 'E:\Github\buaa-learning-toolkit\work\review'
& $python skills/obsidian-course-vault/scripts/validate_final_note.py $note
& $python skills/obsidian-course-vault/scripts/review_final_note.py --note $note --semantic-input $packet --output-dir $review
```

按生成的审核提示检查内容并记录 `final_note_review_result.json`。审核结果应包含当前笔记的 SHA-256。仅在校验通过且内容审核允许定稿后刷新完成状态；笔记修改后重新校验和审核。审核包放在 Obsidian 库外。

## 5. 刷新课程总览

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name '<课程名称>' --skip-buaa-sync
```

检查课次页面、课程总览、已整理课次、待整理回放与课程事务。此命令的具体规则以组件的 SKILL.md 为准。
