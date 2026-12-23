# BUAA Learning Toolkit

用于提取北航课堂回放和 SPOC 课件，并配合 AI 助手整理 Obsidian 课程笔记。本仓库包含两个配套技能：`buaa-classroom-summarizer` 和 `obsidian-course-vault`。

## 优点

- 从课堂入口获取回放、转写和匹配课件，减少手动查找资料。
- 结合教师讲解与课件组织笔记，并按本节教学内容选择整理方式。
- 用来源定位和当前版本复核记录支持后续查证与修订。
- 将课次笔记、概念关联、课程进度和事务汇总到 Obsidian。
- 复用已有提取材料和审核结果，便于持续整理整学期课程。

## 1. 准备环境

以下命令以 Windows 为例，需要：

- Python 3.12、PowerShell 7 和 Git。
- Chrome 或 Edge，以及有权访问目标课程的北航账号。
- Obsidian 和目标课程库目录。
- 能读取本地文件、运行脚本的 AI 助手。

## 2. 下载与安装依赖

```powershell
git clone https://github.com/Yiiixiii/buaa-learning-toolkit.git
cd buaa-learning-toolkit
pwsh -File scripts/setup.ps1
```

安装脚本在仓库中创建 `.venv`，安装运行和测试依赖。后续命令均从仓库根目录执行。

如果使用 Playwright 自带的 Chromium，再执行：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

使用本机 Chrome 或 Edge 时，可在提取命令中通过 `--browser-channel` 选择，参数值见相应脚本的 `--help`。

## 3. 让助手读取技能

在 AI 助手中打开本仓库，并让它读取：

- [课堂资料提取技能](skills/buaa-classroom-summarizer/SKILL.md)
- [Obsidian 课程库技能](skills/obsidian-course-vault/SKILL.md)

也可以将这两个技能目录安装到助手配置的技能目录中，保持两者位于同一个父目录下。安装位置以所用助手的配置为准；本仓库的 `setup.ps1` 负责 Python 依赖，不负责注册技能。

## 4. 提供课程信息并开始整理

从课堂网站复制课程页或单节回放地址，提供要整理的课次、目标课程库，以及手头已有课件的路径。可直接使用以下请求：

```text
请读取 skills/buaa-classroom-summarizer/SKILL.md 和
skills/obsidian-course-vault/SKILL.md，并整理以下课程：

课程页面或回放地址：<URL>
课次：<日期或 sub_id>
目标 Obsidian 库：<绝对路径>
已有课件：<文件路径；没有则省略>

提取课程材料，完成笔记整理与复核后写入目标课程库。
```

首次访问或会话过期时，在工具打开的浏览器窗口中完成登录。课堂回放与 SPOC 分别验证登录；无需向助手发送密码或验证码。

已有课程库可直接使用。若需要新建库或配置课程，参照 [使用指南](docs/WORKFLOW.md) 的第 1 节。

## 5. 手动提取材料

只想先获取单节回放材料时，运行：

```powershell
.\.venv\Scripts\python.exe skills/buaa-classroom-summarizer/scripts/extract_buaa_classroom.py '<livingroom URL>' --output-dir './work/lesson' --export-markdown-note --markdown-note-mode final-explained
```

获取课程的回放列表：

```powershell
.\.venv\Scripts\python.exe skills/buaa-classroom-summarizer/scripts/collect_buaa_course_replays.py '<coursedetail URL>' --output-dir './work/course'
```

下载对应课程的课件：

```powershell
.\.venv\Scripts\python.exe skills/buaa-classroom-summarizer/scripts/extract_buaa_spoc_files.py '<livingroom URL>' --output-dir './work/spoc' --download-extensions '.ppt,.pptx,.pdf'
```

提取命令生成材料和整理包；后续由 AI 助手阅读来源、撰写笔记并执行复核。正式笔记写入指定 Obsidian 库，提取材料与审核记录保存在库外工作目录。各脚本可加 `--help` 查看完整参数。

## 6. 查看结果与继续任务

在目标课程目录查看课次笔记、`00-课程总览.md`、`已整理课次.md` 和 `回放同步.md`。资料尚未生成或内容待核对时，查看相应待办记录。继续整理时提供同一课程和工作目录，让助手核对已有进度后处理。

完整的配置、整理、校验与课程维护命令见 [使用指南](docs/WORKFLOW.md)。

## 常见问题

| 问题 | 处理方式 |
| --- | --- |
| 登录失效 | 在提取命令中使用 `--browser-runtime-auth --browser-channel auto`，按浏览器提示登录 |
| 回放正常但课件无法访问 | 单独完成 SPOC 登录，再核对课程名称和文件列表 |
| 安装后助手没有读取技能 | 提供实际 `SKILL.md` 路径，让助手读取；检查两个技能目录是否相邻 |
| 提取完成但还没有正式笔记 | 将整理包交给助手继续撰写和复核；材料提取是笔记流程的一部分 |

## 开发与许可

运行测试：

```powershell
.\.venv\Scripts\python.exe scripts/run_tests.py
```

开发约定见 [CONTRIBUTING.md](CONTRIBUTING.md)，组件来源与许可状态见 [SOURCES.md](SOURCES.md)。仅访问账号有权限使用的材料；登录会话、个人配置、下载资料和笔记保存在独立数据目录，不提交到本仓库。
