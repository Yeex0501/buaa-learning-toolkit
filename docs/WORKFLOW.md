# 使用指南

制作或续编纸质开卷资料：在根目录运行 `python -I -B start.py --exam`。按[开卷资料](../skills/open-book-exam-kit/SKILL.md)执行；[制作指南](../skills/open-book-exam-kit/references/printing.md)中的相对命令从该技能目录运行。每册按目录、题干索引、正文排列。执行 inventory、check、build，复核灰度样张和全部题解后执行 verify 与 publish。续编先用 changes 比较来源和章节。以下为回放和课堂笔记流程。

先读[从课堂到 Obsidian 的核心流程](../skills/obsidian-course-vault/references/course-workflow.md)。下文按实际操作列出脚本和输入输出。整理并入库时，脚本准备好材料后，助手接着完成第 4—7 节。

## 环境准备

以下以 Windows、Python 3.12、PowerShell 7 和 Git 为例。课堂采集使用 Chrome 或 Edge 和有权访问相应课程的北航账号；整理笔记还需提供目标 Obsidian 库。课堂回放与 SPOC 分别在浏览器中登录。

```powershell
git clone https://github.com/Yiiixiii/buaa-learning-toolkit.git
cd buaa-learning-toolkit
pwsh -File scripts/setup.ps1
```

安装脚本在仓库根目录创建 `.venv` 并安装 Python 依赖。让能读取本地文件、运行命令的助手从 [START.txt](../START.txt) 开始，按任务读取对应技能。单独安装技能时，保持 `skills/` 下三个目录同级。

以下命令从仓库根目录执行。先替换示例中的课程 URL、名称、课次 ID 和本机路径。

## 从现有课程恢复

按 [启动说明](../START.txt) 在仓库根目录运行 `python -I -B start.py --course-dir "<已有课程目录>"`。目录应为包含 `course-config.json` 的课程文件夹。启动过程只读取文件；包指纹用于识别混装，来源可信性由取得源码的渠道保证。

- `candidate`：已从配置的课程页或已有回放链接恢复列表入口。用下面第 2 节的列表命令，把输出的 `course.url` 作为 `$courseUrl`，先将结果保存到独立的库外目录。验证平台课程名、学期、班次及已有回放身份后才复用工作目录。空表或请求失败须单独核实。
- `check_identity`：同一配置有多个候选课程或租户，按学期与选课记录分别核对。
- `check_config` 或 `need_source`：检查用户提供的课程链接、现有笔记中的回放链接和授权工作目录内的课程元数据。仍缺信息时再请求课程页。登录失效时，按回放技能使用专用浏览器登录。
- 可继续处理现有完整材料。已完成的旧课依据原始通过记录复用，结构检查发现的历史项目保留给用户决定。

维护代码时，若改动了入口文档、技能脚本或规范，核对差异后在根目录执行 `python -c "import start; print(start.fingerprint(start.ROOT))"`，用结果更新 `start.py` 内的 `BUNDLE` 并运行全套测试。

## 1. 选择课程库与工作目录

```powershell
$python = '.\.venv\Scripts\python.exe'
$vault = '<Obsidian 库的绝对路径>'
$course = '<课堂平台上的课程名称>'
$courseUrl = '<coursedetail URL>'
$materials = Join-Path (Get-Location) 'work/course'
$review = Join-Path $materials 'lessons/<sub_id>/final_note_review'
```

材料和审核目录须位于 Obsidian 库外。已有课程库可直接使用；新库可以通过以下命令创建课程目录：

```powershell
& $python skills/obsidian-course-vault/scripts/init_obsidian_course_vault.py --obsidian-dir '<Obsidian 安装目录>' --vault-dir $vault
```

添加课程前，先确认规范课程名称、学期和实际授课班级，并检查是否已有对应目录。确认需要新增后执行：

```powershell
& $python skills/obsidian-course-vault/scripts/add_course.py --vault-dir $vault --course-name $course
```

课程名称以经核实的平台元数据为依据。规范名称、学期与授课班级均一致时，可以在已有课程目录中汇集多个课堂来源，并保留各自的 URL、`course_id` 和课次 `sub_id`。教师、教室或 `course_id` 变化本身不构成新课程；仅名称相同也不足以合并不同学期或班级。已有目录、课次标题和用户编辑应保留。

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

## 3. 检查并获取匹配课件

```powershell
& $python skills/buaa-classroom-summarizer/scripts/extract_buaa_spoc_files.py '<livingroom URL>' --output-dir './work/spoc' --download-extensions '.ppt,.pptx,.pdf'
```

工具根据课堂元数据推导 SPOC 课程文件入口。回放与 SPOC 使用独立会话，须分别验证。需要登录时，先完成 SPOC 首页的统一认证，再返回课件页面。确认真实课程名称与文件列表后，再判断资料是否可用；认证页、403 或未加载的页面应作为访问问题处理。

核对下载文件的标题、章节、页数、内容及版本，并与本节讲授范围匹配。用户提供的文件也按同样方式核对，只读取用户指定的材料。将匹配课件及其页码位置登记到库外材料索引，供写作与审核读取。

原始课件暂缺时，可继续整理有来源的讲授内容，并记录待补课件。资料暂缺是证据状态，不能据此认定教师长期采用某种教学风格。仅凭课件补写的内容须有用户授权，并标明其来源边界。

## 4. 确认本节教学特点

先读本课的 `course-config.json` 和 `teaching-profile.json`（若有），核对适用范围。再完整阅读 [教学特点与笔记要求](../skills/obsidian-course-vault/references/teaching-profiles.md)、本节转写及匹配课件。

教学配置包含两个维度：

- **资料关系 `source_policy`**：普通课件加讲解使用 `dual-source`；讲授主导使用 `lecture-led`；用户指定且匹配课件已完整读取时可使用 `courseware-led`。
- **教学任务 `modules`**：按内容组合数理推导、算法、机制、实验操作等模块，使用各模块的完整性检查要求。

优先采用本次用户要求和本课次证据，再参考已确认的教师、章节或课次范围。教师变化、进入新章节或转为上机、演示、讨论时重新判断。具体配置字段与示例集中维护在上述参考文档中。

以下命令只读取配置并显示匹配结果。`$courseDir` 应指向已确认的实际课程目录；其他参数替换为已核实值，未知的可选参数可省略。

```powershell
$courseDir = '<实际课程目录的绝对路径>'
& $python skills/obsidian-course-vault/scripts/resolve_teaching_profile.py --course-dir $courseDir --lesson-id '<sub_id>' --teacher '<已核实教师>' --chapter '<已核实章节>' --date '<YYYY-MM-DD>' --academic-term '<学期标识>'
```

`confirmed_for_scope` 表示配置匹配到有证据的适用范围，不代表笔记内容已通过审核。`needs_confirmation` 表示需由 AI 助手阅读实际来源后确认，通常不必询问用户。若关键课程身份或材料归属仍无法确认，再向用户求证。

确认后将来源和适用范围记入 `teaching-profile.json`，保留历史范围。历史课次优先按 `lesson_ids` 匹配；日期范围还需限定教师或章节。新课次不能仅因课程名称相同就沿用旧分类。

## 5. 准备整理包并撰写笔记

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name $course --course-page-url $courseUrl --replay-output-dir $materials --draft-replay-sub-ids '<sub_id>' --replay-note-mode final-explained --skip-buaa-sync
```

`--skip-buaa-sync` 复用第 2 步的提取结果。需要重新同步平台状态时，可省略该参数。`final-lite` 适用于简明笔记，`final-explained` 适用于详细讲解；两者均须满足本节来源覆盖与审核要求。

命令生成库外的 `semantic_rebuild_input.json` 和整理提示。课程库入口会读取教学配置，将解析结果写入 `teaching_profile`；单节提取入口的初始值仍待确认。AI 助手须检查生成包中的实际结果，补充已确认的本节资料关系、教学模块、来源及适用范围。复用旧包时，也要核对配置和材料是否变化。

读取整理包、完整转写、匹配课件及必要图像后，结合已有课程上下文撰写正文。在库外保留“讲授区间／课件页／知识或题目／正文位置／覆盖状态”的对应记录。重复表达可合并，实质条件、例外、数字和子问须完整保留。

沿课堂时间顺序，用 `## 1. 主题`、`### 1.1 子问题`、`### 1.2 方法` 展开完整课次。按实际讲授顺序配对每页图和解释，跳页、回讲也跟着老师走。沿用课堂定义、符号、参考方向和解题方法，展开相邻步骤的依据。复核时分别记录图文对应范围与原方法的来源。

- 交代概念背景、对象、条件、过程、因果、结论与边界。使用中立、书面化的短句，每句优先表达一个主要关系。
- 数理与算法内容保留完整题面、原图、已知条件、符号、单位、推导或逐轮计算、答案及适用范围。课堂解法、作业与补充解答分别注明来源。
- 讲授主导内容沿教师的解释组织，保留口头补充的例子、比较和限制；双源内容分别检查课件与讲解的覆盖。
- 实验与上机内容写清目标、环境、准备、操作顺序、命令参数、输入输出、检查标准、排错和保存提交要求。未知参数列为待确认。
- 连续推导和操作按局部序号展开，每一步说明依据。课前复习板书用于衔接前课与本课。精确定义和题干保持原意，再分点解释。
- 上机与实验以教师实际演示为主线，记录起始目录或界面、每步操作、输出及检查。静默操作、环境切换和纠错需查看对应屏幕画面；区分教师示例与学生任务。
- 将有依据的“重点掌握”“明确不考”“了解即可”“仅作拓展”分别记录，并保留准确适用范围。跳过某页或课件中出现某主题，都不足以判断考试要求。
- 保留简短来源链接、页码、必要的回放时间范围和影响理解的证据限制。采集起点、音轨偏移、课间、下载登录和处理进度放在库外记录。
- 就地解释概念和板书，在教师提到要求时写明作业与考试范围，保留课次元数据。

### 图像选择与替换

课件图像优先使用匹配版本的原始 PPT/PDF 页面，其次使用课堂 PPT 视频流。原始版本与课堂页面不一致时，采用实际课堂 PPT 流。板书、手写批注和现场器材使用教师画面；沿教师画面全程约每 5 分钟筛查，在书写、擦板、推导或音频提示附近加密检查，并将可确认内容合并到正文。

PPT 流缺失或不可用时，可使用可读投影裁剪，并在库外记录原因。替换前逐张检查真实内容、页码、上下文和清晰度，保留原图。图像放在对应题目或解释附近；模糊且影响关键条件的内容保留待核对，不猜补。

课程库笔记所需的 frontmatter、诊断状态与课程对齐规则见 [课程库技能说明](../skills/obsidian-course-vault/SKILL.md)。平台转写缺失或不完整时，比较授权音轨，优先使用已配置的本地转写流程补齐，复核覆盖后继续。仍缺证据的部分标明具体时段。

## 6. 校验和全文审核

```powershell
$note = '<课次笔记的绝对路径>'
$packet = '<semantic_rebuild_input.json 的绝对路径>'
& $python skills/obsidian-course-vault/scripts/validate_final_note.py $note
& $python skills/obsidian-course-vault/scripts/review_final_note.py --note $note --semantic-input $packet --output-dir $review
```

AI 助手按生成的审核提示另行执行全文复核，对照完整来源和有效 `teaching_profile`，逐项检查各模块的实质内容、图像、事务及考试范围。在 `final_note_review_result.json` 中记录 `teaching_profile_check` 等审查结果。当前环境允许委派时可使用独立审核助手；否则由当前助手单独执行复核过程，审核期间不编辑笔记。

审核者在 `slide_pairing_check` 和 `notation_method_check` 中分别填写 `status`、`source`、`evidence`。逐页检查图片和讲解，按课堂材料核实定义、记号和推导。通过填 `pass`；需修改填 `needs_revision`；确实不适用填 `not_applicable`，同时写出来源范围和具体原因。记录完成后执行：

```powershell
& $python skills/obsidian-course-vault/scripts/verify_review.py --note $note --review-dir $review
```

新课使用上述核验。总览可沿用与当前字节一致的历史通过记录。通过结果必须满足 `decision=pass`、`finalization_allowed=true`，且 `reviewed_note_sha256` 等于当前笔记与审核输入包中的 SHA-256。正文、公式、题目或图片链接修改后，应重新校验和全文审核；图片文件本身被替换时，也需重新核对其内容与引用。格式检查和自动测试不能替代来源对照。

审核者填写 `review_scope`、`source_checks`、`image_checks`、`readability_check` 和适用的 `demonstration_check`，明确实际读取材料、哈希和覆盖范围。阅读完整转写与完整回听音频分别报告；链接有效与已逐张视觉核对分别报告。字段由实际审核者填写，生成模板不代表检查完成。

既有笔记仅修改表达时，参照 [分层复核要求](../skills/obsidian-course-vault/references/lesson-authoring-and-review.md) 保留修订前全文及匹配哈希的来源通过记录，确认来源和图像未变化，再审全部差异及当前全文。将基线和差异核验写入 `baseline_review`、`changed_content_check`。新知识、公式、考试范围或来源变化需要回到对应材料；缺少可核实基线时按来源复核处理。原证书继续绑定原字节，新记录绑定当前字节。

校验通过、内容审核允许定稿且语义整理完成的课次才能计入完成状态。审核包保持在课程库外。

## 7. 发布、更新课程总览并回读

比对库内现状与整理前基线，保留手改；合并后重新核验最终版本。按课程原目录发布通过的正文和配图，原件按授权归档。已有专用总表的库沿用它的汇总流程。使用默认阅读布局时执行：

```powershell
& $python skills/obsidian-course-vault/scripts/maintain_obsidian_course.py --vault-dir $vault --course-name $course --replay-output-dir $materials --skip-buaa-sync
```

课程总览的自动索引区按日期链接课次。保留个人备注；遇到索引区手改时先核对差异再合并。回放课按 `replay_sub_id` 匹配库外 `lessons/<sub_id>/final_note_review/` 下的审核输入和通过记录。请复用同一工作目录。同步诊断与待办位于 `$materials/reports/`。

使用已有课程时先保存初始结构检查结果，发布后再次运行：

```powershell
& $python skills/obsidian-course-vault/scripts/verify_review.py --note '<库内课次绝对路径>' --review-dir $review
& $python skills/obsidian-course-vault/scripts/check_reading_layout.py --vault-dir $vault --course-dir $courseDir
```

初始结构检查只用第二条命令。发布后从总览进入课次，打开课件与正文配图，核对内容和清晰度、返回链接及当前版本。处理新引入的问题后，交付已入库链接和仍待处理的具体事项。

## 常见问题

| 情况 | 处理方式 |
| --- | --- |
| 登录过期或 Cookie 复用失败 | 使用运行时浏览器登录，并确认账号可访问相应课程 |
| SPOC 页面显示空课程或“未发布” | 从 SPOC 首页完成统一认证，再返回课程文件页并检查课程标题和文件列表 |
| 转写为空 | 检查可用音轨与本地转写条件，补齐后复核；仍缺材料时登记具体缺口 |
| 教学配置返回 `needs_confirmation` | 由 AI 助手阅读本节来源，检查教师、章节和授课形式，确认后更新适用范围及整理包 |
| 笔记没有出现在课程总览 | 检查 frontmatter、转写覆盖、校验结果及当前哈希对应的审核结果 |
| 修改技能后助手仍使用旧版本 | 确认助手读取的是修改后的 SKILL.md 和脚本路径 |

进一步的参数与内容规则见 [课堂技能说明](../skills/buaa-classroom-summarizer/SKILL.md) 和 [课程库技能说明](../skills/obsidian-course-vault/SKILL.md)。
