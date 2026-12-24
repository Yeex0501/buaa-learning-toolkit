# BUAA Learning Toolkit

用于提取北航课堂回放和 SPOC 课件，并配合 AI 助手整理 Obsidian 课程笔记。本仓库包含两个配套技能：`buaa-classroom-summarizer` 和 `obsidian-course-vault`。

## 把工具包交给 AI 助手

把[启动说明](START.txt)和课程任务一起发给助手。若助手访问 GitHub 遇到证书错误，请用能正常访问的浏览器[下载完整 ZIP](https://github.com/Yiiixiii/buaa-learning-toolkit/archive/refs/heads/main.zip)，直接随任务附上。请在 Obsidian 之外的独立目录解压。启动检查只依赖 Python 标准库，课堂平台访问仍需要网络与有效登录。

```powershell
python -I -B start.py
# 已有课程时改用下面的命令
python -I -B start.py --course-dir "<已有课程目录>"
```

`package_ok` 表示本地组件与该包的版本一致，`bundle` 是内容指纹。检查只定位文件，助手还需按 `read` 路径实际阅读。断网时只能核实手里的版本。文件缺失或版本不匹配时换用同一份完整源码。课程状态与下一步见[使用指南](docs/WORKFLOW.md)。

## 从仓库链接开始整理

收到仓库链接并受托整理课程时，先读取当前默认分支的两个入口：[课堂回放](skills/buaa-classroom-summarizer/SKILL.md) 和 [课程笔记](skills/obsidian-course-vault/SKILL.md)。按 [写作与复核规范](skills/obsidian-course-vault/references/lesson-authoring-and-review.md) 整理。使用同一版本的脚本、提示和校验器。已复制到本机的技能需要一起更新。

**默认交付**：每门课从 `01-Courses/<课程>/00-课程总览.md` 按日期进入 `课次/`，原件和固定配图放在 `资料/`。总览直接链接课次。概念、板书、作业和考试要求在课堂讲到的位置讲清。采集、同步、进度和复核记录保存在库外工作目录。

**怎样写一堂课**：依教师讲课顺序，用 `## 1. 主题`、`### 1.1 子问题`、`### 1.2 方法` 组织完整讲授课。写清这一步要解决什么、依据是什么、结果如何引出下一步。并列条件分点，例题逐步推导，按实际讲授顺序配对每页图和解释，跳页、回讲也跟着老师走。沿用课堂定义、符号、参考方向和解题方法，展开相邻步骤的依据。复核时分别记录图文对应范围与原方法的来源。只整理教师讲解和有据可查的课程材料。交付前对照来源复核全文、标题层级、配图和实际文件清单。

**复习与查找**：首次出现的定义和条件写在本节。按教师实际举例写出选择依据、适用情形和易混区别；例题从原图、题干到每一步所用关系、单位、方向和检验。开卷课用可搜索的小标题、关键词和就近的同类比较；闭卷课给出能独立复述的完整表述，标明教师明确的重点和考试边界。考核方式按本课证据确认。

交付前运行 `python skills/obsidian-course-vault/scripts/check_reading_layout.py --vault-dir "<库根目录>" --course-dir "<课程绝对路径>"`，核对目录、总览链接、课次收录及正文结构。已有课程先运行一次以区分个人资料与本次生成项。新建课程的新增问题须先修正；保留旧文件和手动编辑。此检查仅覆盖结构，正文另做来源复核。

## 优点

- 从课堂入口获取回放、转写和匹配课件，减少手动查找资料。
- 结合教师讲解与课件组织笔记，并按本节教学内容选择整理方式。
- 用来源定位和当前版本复核记录支持后续查证与修订。
- 从课程总览进入按课堂顺序编排的图文笔记。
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
| 安装后助手没有读取技能 | 提供实际 `SKILL.md` 路径，让助手读取；检查两个技能目录是否相邻 |
| 提取完成但还没有正式笔记 | 将整理包交给助手继续撰写和复核；材料提取是笔记流程的一部分 |

## 开发与许可

运行测试：

```powershell
.\.venv\Scripts\python.exe scripts/run_tests.py
```

开发约定见 [CONTRIBUTING.md](CONTRIBUTING.md)，组件来源与许可状态见 [SOURCES.md](SOURCES.md)。仅访问账号有权限使用的材料；登录会话、个人配置、下载资料和笔记保存在独立数据目录，不提交到本仓库。
