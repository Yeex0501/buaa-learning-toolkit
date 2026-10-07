# BUAA 学习工具集

将北航课堂回放、课程转写和 SPOC 课件整理为可持续维护的 Obsidian 课程笔记。仓库共同维护资料提取和课程库管理两个组件，面向个人学习与版本维护。

这是对已有本地技能及其维护版本的整合。来源与许可核对记录见 [SOURCES.md](SOURCES.md)。

## 工作流程

1. 从课堂回放或课程页提取回放列表、转写及元数据。
2. 按需获取 SPOC 原始 PPT/PDF 等课程材料。
3. 建立课程目录并准备包含来源路径、时间锚点和课程上下文的语义整理包。
4. 由 AI 助手读取完整转写和实际使用的课件，撰写课程笔记及课程事务。
5. 校验笔记，再按审核提示执行内容审核；通过后更新 Obsidian 课程总览和跟踪表。

脚本负责提取、结构维护与校验；笔记理解和内容审核由 AI 助手完成。运行提取命令会产生学习材料和整理包，正式笔记须完成撰写、校验及内容审核。

## 目录

```text
skills/
  buaa-classroom-summarizer/   # 回放、转写、SPOC 课件、笔记校验
  obsidian-course-vault/      # 课程库、课次、概念、事务与完成状态
scripts/
  run_tests.py               # 在独立进程中运行两套测试
  setup.ps1                  # 创建环境并安装依赖
  test.ps1                   # 运行测试
  verify_snapshot.py         # 校验收录源码的 SHA-256
docs/                        # 操作步骤、维护说明和源码快照
```

两个技能须保持为同一父目录下的相邻文件夹，课程库组件通过该布局调用课堂提取组件。

## 环境准备

建议 Python 3.12、PowerShell 7、Chrome 或 Edge，以及 Obsidian。

在仓库根目录执行：

```powershell
pwsh -File scripts/setup.ps1
.\.venv\Scripts\python.exe scripts/run_tests.py
```

首次需要 Playwright 浏览器时执行：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

BUAA 登录使用你已有的浏览器会话；会话过期时，在工具打开的浏览器内完成登录。实际课程访问需要相应账号和访问权限。

## 使用与维护

- [完整使用步骤](docs/WORKFLOW.md)：提取、课程目录、笔记整理、审核和写入。
- [维护说明](docs/MAINTENANCE.md)：依赖、测试、版本提交和技能同步。
- [来源记录](SOURCES.md)：本地收录来源、快照、署名与许可状态。
- [课堂工具说明](skills/buaa-classroom-summarizer/SKILL.md)。
- [课程库说明](skills/obsidian-course-vault/SKILL.md)。

在 AI 助手中使用时，让助手读取两个 SKILL.md，并按课堂技能的任务路由加载 references。默认路径以课程转写为主要证据；需要课件主导的课程，应同时明确阅读原始课件并核对相应工作流规则。

## 数据管理

本仓库用于代码、工具说明与测试。个人课程笔记在独立 Obsidian 库中维护；下载材料和审核包放在库外工作目录。浏览器会话、Cookie、账户配置、缓存、录音与课程资料按个人数据处理。

`.gitignore` 覆盖常见运行目录及登录缓存。提交前仍需检查新文件与实际暂存内容。仓库当前用途为私人维护；发布或再分发前须核对上游来源与许可。
