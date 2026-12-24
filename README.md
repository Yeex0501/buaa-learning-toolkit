# BUAA Learning Toolkit

用于提取北航课堂回放和 SPOC 课件，并配合 AI 助手整理 Obsidian 课程笔记。还可以直接从本地课程材料制作纸质开卷考试资料。

## 制作开卷考试资料

把仓库链接、课程材料和输出目录交给助手，说明：“请从 START.txt 走开卷资料流程，按章节制作理论和实验分册，完整展开例题，生成三类索引，逐页核对打印效果。”

运行 `python -I -B start.py --exam`，按[开卷技能](skills/open-book-exam-kit/SKILL.md)和[制作指南](skills/open-book-exam-kit/references/printing.md)执行。支持根据题干、已知条件和所求反查具体例题与打印页，按需生成六页合印。可只安装该技能的 Python 依赖、XeLaTeX 和 Poppler；本地材料可独立使用。

## 整理一门课

从课程总览点进课次，只读标题就能看见这堂课解决问题的顺序；展开任一小节，就能查到条件、原图、教师的解释、推导和结论。

[完整核心流程](skills/obsidian-course-vault/references/course-workflow.md)是课堂回放和 Obsidian 两个技能共用的工作方法。受托整理并入库时，逐节执行到回读验收：

1. **认准课次**。核对学期、班次、时间和回放身份，查看已有笔记、材料与复核进度，从尚缺的步骤接续。
2. **还原课堂**。检查转写覆盖，匹配课件，查看板书与演示。把每段讲解对齐到时间、页码和实际问题。
3. **理清主线**。通读全课，找出老师从哪个问题出发、原有办法在哪里受限、为什么引入下一步。用 `1 / 1.1 / 1.2` 表达这条主线。
4. **写成可学的正文**。每张固定图下紧跟本页解释。定义、方法选择、原题和解法就地展开。开卷课能按条件查方法，闭卷课能独立复述、重做。
5. **回到材料复核**。从讲解查遗漏，从笔记查依据，再用课堂提问检验读者能否找到答案。另行复核最终版本。
6. **入库并回读**。保留个人编辑，核对实际文件、图和链接，按日期更新课程总览。交付已完成的课次链接，保存可接续的进度。

每门课的阅读入口是 `01-Courses/<课程>/00-课程总览.md`，正文在 `课次/`，原件与固定配图在 `资料/`。概念、板书、作业和考试范围在讲到的位置说明。转写、处理进度与审核记录存放在库外。

## 开始使用

把[启动说明](START.txt)、课程范围和目标库交给助手。使用[完整源码包](https://github.com/Yiiixiii/buaa-learning-toolkit/archive/refs/heads/main.zip)或下方 Git 命令取得三个技能。环境、命令和验收步骤见[使用指南](docs/WORKFLOW.md)。

## 1. 准备环境

以下命令以 Windows 上的北航课堂采集与 Obsidian 笔记为例，需要：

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
- [开卷考试资料技能](skills/open-book-exam-kit/SKILL.md)

也可以将这三个技能目录安装到助手配置的技能目录中，保持它们位于同一个父目录下。安装位置以所用助手的配置为准；本仓库的 `setup.ps1` 负责 Python 依赖，不负责注册技能。

## 4. 提供课程信息并开始整理

从课堂网站复制课程页或单节回放地址，提供要整理的课次、目标课程库，以及手头已有课件的路径。可直接使用以下请求：

```text
请按仓库根目录 START.txt 验证工具包、读取两个技能，并整理以下课程：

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

从课程总览打开课次，按小节查找讲解、推导和原图。继续处理时提供原工作目录，回放状态见其 `reports/`。

已有库可按需启用[课程阅读侧栏](skills/obsidian-course-vault/assets/课程阅读.css)：把该文件复制到目标库的 `.obsidian/snippets/`，在「设置 → 外观 → CSS 代码片段」开启。它仅调整文件列表中历史管理页、概念目录及板书目录的可见性；关闭即可恢复。已有总览和正文保留原文，修订时先核对个人编辑。

完整的配置、整理、校验与课程维护命令见 [使用指南](docs/WORKFLOW.md)。

## 常见问题

| 问题 | 处理方式 |
| --- | --- |
| 登录失效 | 在提取命令中使用 `--browser-runtime-auth --browser-channel auto`，按浏览器提示登录 |
| 回放正常但课件无法访问 | 单独完成 SPOC 登录，再核对课程名称和文件列表 |
| 安装后助手没有读取技能 | 提供实际 `SKILL.md` 路径，让助手读取；检查配套技能目录是否相邻 |
| 提取完成但还没有正式笔记 | 将整理包交给助手继续撰写和复核；材料提取是笔记流程的一部分 |

## 开发与许可

运行测试：

```powershell
.\.venv\Scripts\python.exe scripts/run_tests.py
```

开发约定见 [CONTRIBUTING.md](CONTRIBUTING.md)，组件来源与许可状态见 [SOURCES.md](SOURCES.md)。仅访问账号有权限使用的材料；登录会话、个人配置、下载资料和笔记保存在独立数据目录，不提交到本仓库。
