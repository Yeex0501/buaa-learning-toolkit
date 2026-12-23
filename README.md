# BUAA Learning Toolkit

将北航课堂回放、课程转写和 SPOC 课件整理为 Obsidian 课程知识库，串联资料获取、笔记撰写、质量检查和课程进度维护。

适合希望持续整理课程笔记、回看课堂重点，并在学期内维护作业、考试和概念关联的北航学生。项目由 Python 工具和 AI 助手技能组成：脚本处理资料与目录，AI 助手阅读课程材料并撰写、审核笔记。

## 功能

| 环节 | 功能 |
| --- | --- |
| 课堂资料 | 读取单节回放或课程页面，获取回放列表、转写、元数据和时间锚点 |
| 原始课件 | 根据课堂信息查找 SPOC 课程文件，按需下载 PPT、PDF 等资料 |
| 教学特点 | 按本节教师、章节和授课形式，确认资料关系与可组合的教学任务模块 |
| 课程笔记 | 为 AI 助手准备完整来源、课程上下文与本节整理要求，支持简明或详细笔记 |
| 内容检查 | 校验格式与课堂时间范围；按教学模块复核全文，审核结果关联当前笔记哈希 |
| Obsidian 维护 | 管理课次、概念链接、课程总览、已整理课次、待整理回放及课程事务 |

## 按教学特点整理

每节课先根据实际材料确认资料关系，再选择适用的教学任务模块。同一课程可以同时包含多种模块；教师、章节或授课形式变化后重新判断，并保留历史适用范围。

| 资料关系 | 适用情况与整理方式 |
| --- | --- |
| `lecture-led` 讲授主导 | 教师口头展开或选择性使用课件。按完整讲授逻辑组织，保留解释、条件、例子和限制；课件用于核对术语、公式及图示。 |
| `dual-source` 双源结合 | 课件与讲解共同构成学习内容。分别核对课件的定义、题目、图表，以及教师的原因解释、步骤、案例和要求。 |
| `courseware-led` 课件主导 | 用户指定课件框架，且匹配版本已完整读取。按课件结构组织，结合讲解确认实际授课范围，并标明课件独有内容。 |

教学任务模块涵盖数理推导与做题、算法、机制、实验与上机、工程系统、研究案例、概念论证和展示讨论。例如，数理内容需保留完整题面、符号、单位与求解步骤；实验内容需交代准备、操作、输入输出和成功检查标准。详细分类、配置示例与验收要求见 [教学特点与笔记要求](skills/obsidian-course-vault/references/teaching-profiles.md)。

笔记面向仅凭正文学习的读者，使用中立、书面化的中文和清晰的短句，交代前因后果。考试范围按有证据的“重点掌握”“明确不考”“了解即可”等要求记录。课件图片优先使用匹配的原始页面或课堂 PPT 流；板书、手写批注和器材使用教师画面。正文保留简短来源、页码与必要时间定位，采集与处理记录放在库外。

连续推导和操作按理解需要编号，说明每一步的依据。课前复习板书用于连接前课结论与本节问题。上机和实验按教师的实际演示重建起始环境、操作、参数、输出检查和纠错，区分课堂示例与学生任务。精确定义和题面保留原意，不以句长阈值机械改写。

复核记录分别说明实际读取的来源、文字逻辑检查和视觉检查范围。旧笔记的表达修订可在来源未变化且基线证据完整时沿用原来源核验，同时审核全部差异与当前全文。具体条件见 [学习正文与分层复核](skills/obsidian-course-vault/references/lesson-authoring-and-review.md)。格式、路径和哈希检查仅证明相应工具条件。

## 使用条件

- Python 3.12、PowerShell 7。下面的安装与命令示例以 Windows 为例。
- Chrome 或 Edge，以及有权访问相应课程的 BUAA 账号。
- Obsidian 和一个课程库目录。
- 能读取本地文件并运行 Python 脚本的 AI 助手，用于笔记撰写和内容审核。

课堂提取依赖学校平台提供的材料。普通课件加讲解的课堂按双源结合检查，具体资料关系由 AI 助手阅读来源后确认。原始课件暂缺时，继续处理有依据的讲授内容并保留待补记录；转写缺失或不完整时，保留等待或待核对状态。正式笔记须通过来源覆盖检查、格式校验和当前版本的全文审核。

## 安装

```powershell
git clone https://github.com/Yiiixiii/buaa-learning-toolkit.git
cd buaa-learning-toolkit
pwsh -File scripts/setup.ps1
```

安装脚本创建 `.venv` 并安装运行与测试依赖。也可以自行创建 Python 环境并安装 `requirements.txt`；开发与测试使用 `requirements-dev.txt`。

首次使用 Playwright 自带 Chromium 时执行：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

使用已安装的 Chrome 或 Edge 时，可按各脚本的浏览器参数选择对应浏览器。课堂回放和 SPOC 分别维护登录会话；会话过期后，在工具打开的浏览器中完成登录。

## 开始整理一节课

让 AI 助手打开本仓库，读取两个组件的 `SKILL.md`，再提供课程 URL、目标 Obsidian 库和需要整理的课次。例如：

```text
请读取 skills/buaa-classroom-summarizer/SKILL.md 和
skills/obsidian-course-vault/SKILL.md。

课程页面：<coursedetail URL>
要整理的课次：<日期或 sub_id>
Obsidian 库：<库目录的绝对路径>
笔记风格：详细讲解

核对课程身份与学期，提取该课次的完整转写，并检查、读取匹配课件。
根据实际教师、章节和授课形式确认本节资料关系与教学任务模块。
整理为可独立学习的 Obsidian 笔记，保留完整题面、图示、推理或操作
步骤，以及有依据的重点和考试要求；来源使用简短链接、页码和必要时间定位。
完成格式校验与当前版本的全文审核后，更新课程总览与课程事务。
```

助手按工作流准备材料、撰写笔记并运行检查。你也可以先手动提取单节材料：

```powershell
.\.venv\Scripts\python.exe skills/buaa-classroom-summarizer/scripts/extract_buaa_classroom.py '<livingroom URL>' --output-dir './work/lesson' --export-markdown-note --markdown-note-mode final-explained
```

该命令生成转写、元数据和笔记整理包。后续由 AI 助手阅读完整材料，撰写笔记并完成审核。正式笔记写入 Obsidian，材料与审核包保存在库外工作目录。

完整的课程级命令和笔记定稿步骤见 [使用指南](docs/WORKFLOW.md)。

## 课程库结构

```text
<Obsidian 库>/
├── 01-Courses/       # 课程总览、课次笔记、进度与课程事务
├── 02-Concepts/      # 按课程组织的概念页与知识关联
├── 03-Admin/         # 作业、考试与通知汇总
├── 04-Templates/     # 课程、课次与概念模板
└── 05-Inbox/         # 待整理内容
```

已有 Obsidian 库可以直接使用。新建课程库时，使用初始化脚本创建目录与模板，详见使用指南。

## 项目结构

```text
skills/
├── buaa-classroom-summarizer/  # 课堂与 SPOC 资料提取
└── obsidian-course-vault/     # 课程笔记与知识库维护
scripts/                      # 环境安装与测试入口
docs/WORKFLOW.md              # 完整使用指南
CONTRIBUTING.md               # 开发与维护指南
SOURCES.md                    # 组件来源与许可说明
```

两个组件通过相邻目录调用彼此的脚本。修改或安装到其他技能目录时，保持这一布局，并让 AI 助手读取实际使用版本的说明。

## 数据与权限

仅访问账号有权限使用的课程材料。浏览器会话、Cookie、个人配置、课堂下载资料和个人笔记应保存在独立数据目录；`work/` 等运行目录已列入 `.gitignore`。课程材料的分享与再分发应遵循其来源的使用条件。

## 开发

```powershell
.\.venv\Scripts\python.exe scripts/run_tests.py
```

测试覆盖课堂资料处理、SPOC 标识解析、教学配置匹配及教师/章节/学期变化、课程库维护和笔记校验。自动测试验证工具行为，课程内容的完整性与准确性由 AI 助手对照来源另行复核。GitHub Actions 在推送和 Pull Request 时运行测试。贡献与维护方法见 [开发指南](CONTRIBUTING.md)，组件来源及许可状态见 [来源说明](SOURCES.md)。
