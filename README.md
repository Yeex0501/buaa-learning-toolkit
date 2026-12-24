# BUAA Learning Toolkit

用 AI 助手把课堂回放、课件和作业整理成两种学习资料：**按授课顺序阅读的 Obsidian 笔记**，以及**按题干查找解法的开卷考试 PDF**。

| 我想做什么 | 需要提供什么 | 得到什么 |
| --- | --- | --- |
| 整理北航课堂笔记 | 课程或回放链接、课次范围、Obsidian 库目录 | 课程总览、逐节笔记、课件和固定配图 |
| 制作开卷考试资料 | 本地课程材料、考试范围、输出目录 | 理论与实验分册、完整例解、三类索引 |
| 先整理课堂，再准备考试 | 上述两组信息 | 按时间保留的课堂笔记和按章节重组的打印分册 |

开卷资料也适用于其他学校的课程。已有本地材料时，可以直接制作 PDF。

## 快速开始

选择一个能读取本地文件、运行命令的 AI 助手。复制下面对应的请求，替换尖括号中的内容。助手若无法直接访问 GitHub，可先[下载完整源码包](https://github.com/Yiiixiii/buaa-learning-toolkit/archive/refs/heads/main.zip)，解压后把根目录交给它。

### 整理课堂笔记

```text
请使用 https://github.com/Yiiixiii/buaa-learning-toolkit
先读仓库根目录的 START.txt，按课堂笔记流程整理以下课程。

课程与学期：<课程名、学期>
课程页或回放链接：<URL>
课次范围：<日期、周次或回放 ID>
Obsidian 库：<绝对路径>
已有材料：<可选，课件、录音或上次的工作目录>

按老师提出问题、分析条件、推导和得出结论的顺序写笔记。
把原图、板书和例题放在对应讲解旁。复核后写入课程库，
更新课程总览，回读检查并给出课次链接。
```

**从哪里看：** 打开课程文件夹中的 `00-课程总览.md`。正文在 `课次/`，课件和配图在 `资料/`。续做时提供原课程目录和库外工作目录，方便核对已有进度、复用转写并保留个人批注。

### 制作开卷考试资料

```text
请使用 https://github.com/Yiiixiii/buaa-learning-toolkit
先读仓库根目录的 START.txt，按开卷考试资料流程制作打印版。

课程与范围：<课程名、章节、考试要求>
材料目录：<课件、转写、笔记、板书和作业所在路径>
输出目录：<绝对路径>
打印要求：<例如 A4 黑白打印，另做课件六页合印>

逐页核对课件，按章节编排，理论与实验分册。
例题写清取数、公式、代入、运算和结论。依据课堂提示标星。
生成章节目录、知识点总索引和题干线索索引，复算并逐页核对打印效果。
```

**考场怎么查：** 先翻 `00.pdf`。知道章节就查目录，记得术语就查知识点，只记得题目描述就查题干线索。例如，[示例计划](skills/open-book-exam-kit/assets/plan.json)里的“三次测量、无偏估计”对应样本方差。按 `T01 / 1 (T01.002)` 翻到理论册 `T01.pdf` 第 1 页的 `T01.002` 小节。

**补充新课：** 提供上一版计划、复核记录和新增材料。助手核对受影响的章节，更新正文后重新生成整套索引与打印页码。

## 本地安装与验证

以下以 Windows、Python 3.12 和 PowerShell 7 为例。用 Git 下载仓库，或解压源码包后直接进入仓库根目录。

```powershell
git clone https://github.com/Yiiixiii/buaa-learning-toolkit.git
cd buaa-learning-toolkit
```

在仓库根目录安装依赖：

```powershell
pwsh -File scripts/setup.ps1
```

安装脚本在仓库中创建 `.venv` 并安装 Python 依赖。根据任务选择一条命令，检查工具包版本并查看助手需要读取的文件：

| 任务 | 从仓库根目录运行 | 额外准备 |
| --- | --- | --- |
| 北航课堂笔记 | `python -I -B start.py` | Chrome 或 Edge、已获授权的北航账号、目标 Obsidian 库 |
| 开卷考试资料 | `python -I -B start.py --exam` | XeLaTeX 和 Poppler，详见[打印环境与示例](skills/open-book-exam-kit/references/printing.md) |

返回 `package_ok` 表示工具包版本一致。接下来由助手读取指定流程、核对课程材料、撰写和复核成品。已有课程可在课堂命令后加 `--course-dir "包含 course-config.json 的课程目录"`。

直接使用仓库时，让助手从 [START.txt](START.txt) 开始。若要把 Skill 注册到助手中，将 `skills/` 下的三个目录放入助手的技能目录，保持同级。注册方式由助手决定。

## 操作指南

- **课堂采集**：[回放与 SPOC 技能](skills/buaa-classroom-summarizer/SKILL.md) · [提取回放、下载课件和登录排错](docs/WORKFLOW.md)
- **课堂笔记**：[Obsidian 课程库技能](skills/obsidian-course-vault/SKILL.md) · [写作与复核流程](skills/obsidian-course-vault/references/course-workflow.md) · [可选阅读侧栏](skills/obsidian-course-vault/assets/课程阅读.css)
- **开卷资料**：[开卷考试技能](skills/open-book-exam-kit/SKILL.md) · [十二项编写与验收规范](skills/open-book-exam-kit/references/authoring.md)
- **项目维护**：[开发与测试](CONTRIBUTING.md) · [来源与许可](SOURCES.md)

课堂回放和 SPOC 分别验证登录。请在浏览器中完成认证，密码和验证码留在登录窗口。仅处理有权使用的材料，个人笔记、登录会话和课程原件保存在仓库之外。
