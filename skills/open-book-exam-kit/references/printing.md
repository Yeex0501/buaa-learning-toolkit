# 制作与复核

在本技能目录运行。准备 Python 3.12、`python -m pip install -r requirements.txt`、包含 ctex、Fandol、needspace、amsmath、hyperref 的 XeLaTeX（例如完整 TeX Live）及 Poppler 的 pdftoppm，命令加入 PATH。只用可信脚本和模板。运行示例：

```text
python -X utf8 scripts/exam.py inventory assets/plan.json
python -X utf8 scripts/exam.py check assets/plan.json
python -X utf8 scripts/exam.py build assets/plan.json work/sample-01
python -X utf8 scripts/exam.py verify assets/plan.json work/sample-01
```

最后一步须先完成下方实际审阅。样例为合成的小课程。真实课程在独立工作目录另建 UTF-8 JSON，直接以 [plan.json](../assets/plan.json) 为结构样例，换掉示例数据和路径。原件在授权范围内按需复制到计划所在目录或子目录，保留来源与版本，审查文件留在库外。

## 纸质分册与总索引

现有 build 生成章节 PDF 和独立的 00 总索引。按[分册版式](authoring.md#11-版式与组织)交付时，另在排版源中按卷汇集标题、题干线索与题解位置。先排目录和正文，待目录页数稳定后，用正文页脚生成卷内索引，插在目录之后。核对时分别记录 PDF 物理页序和印刷页码。只调整已有目录与索引的顺序时，移动原页并同步书签和页标签，按新旧对应关系逐页比对内容和画面。

在最终文件上重新生成定位记录与灰度校样。单独记录后处理成品的哈希及人工验收范围，脚本验证结论只适用于它实际检查的版本。

## 输入与续编

续编先运行 `python -X utf8 scripts/exam.py changes 新计划.json 上版目录`，按哈希找出变更来源及其在两版关联的小节。新增材料尚未关联时，根据章节和实际进度补充映射；再读改动处的上下文和受影响的例题，更新全部打印定位。

- 先仅填 sources，运行 inventory 查看哈希和实际单元。每项填字母开头的唯一 id、kind、相对 file。PDF 自动生成 `deck:1` 等物理页，其他文件填非空 units 数组（字符串：时间段、标题、图片编号等），形成 `来源ID:单元`。转写用 kind=转写 的 UTF-8 txt/md。按需把平台转写转换为保留原话与时间的文本。课件 PDF 用 kind=课件；顶层可选 `"handouts":["deck"]` 做六页合印。
- 补 course、edition、tasks（题号或子问 ID 到来源单元的字典，无题用 {}）、excluded（排除单元到逐项理由的字典）、volumes。对照实际清单核查全部题号；同页多题分开登记。可沿用已积累的来源标记，更新时对照上一版 review.json 中的 sources 和原计划，识别新增、删除、重排和更正，记录影响的小节。
- 每卷 kind 为理论或实验、title 为章节名。sections 数组按阅读顺序列小节。每节包含稳定唯一 id、简短纯文本 title、refs 单元数组、terms 检索词数组、clues 三字符串行数组（每行按题干、数据与目标、识别与第一步；脚本补第四列）、blocks 正文。例题紧接知识点，独立一节，example 填 tasks 数组及 question、given、goal、answer，题源列入 refs，blocks 写具体解法。每道子问 ID 只归一处，合并题列全来源。
- 有明确考试依据才填 exam 对象：ref 须为当前 refs 中的转写单元；time 为实际时间、quote 为连续原话、level 取会考、可能考或考试提示。脚本只比对原话是否存在，审核时另核时间、语境和指代。
- 每个 block 一个键：text 是可含 $...$ 的段落；math 是无定界符的 LaTeX（JSON 中反斜杠写两次，多行用 aligned）；table 是含表头、2 至 6 列的字符串二维数组；code 是逐行代码；image 是 `{"id":"board","caption":"参考《原理》第 4 页。横轴……"}`，指向登记的 PNG/JPEG 来源。常用数学命令按脚本许可表处理。只编码已核对的内容；保持文本、代码和公式分开。长表行拆短，避免页内过高。

## 构建与独立审阅

check 检查登记单元、题目映射和考试引文。build 写入全新版本目录，先排章节并从实际 PDF 读取标题定位和页脚，再排 00 总索引。T/L 为理论/实验，后缀为全套顺序号。print 为 PDF，proof 为逐页灰度图，positions.json 为定位，work 为排版中间件。版心溢出或缺字先检查日志，修正后换新目录生成。仅打印 print 内已审阅文件。

对照原件另做一遍内容审阅，逐张打开 proof。填写 review.json，保留 snapshot 原值：

- checks.coverage 写实际核对范围、逐页/逐题去向与排除依据；exam_evidence 写考试提示与范围的核对；calculations 写逐题复算证据；code_and_figures 写代码、板书、图表检查；lookup 写目录、全部定位和换说法盲查结果；print 写排版核查范围。确实不适用写清理由。
- pages 中每份 PDF 每页对应一条实际观察，按页序填写。不能批量填充通过。按编写规范第 12 项验收；有缺陷时继续修改并重建。仅全部通过时填 decision 为 pass，再执行 verify。它检查文件版本和记录完整性，语义与视觉结论由复核者负责。
- 对照目标文件和制作前基线，保留用户修改。发布到指定课程目录的版本子目录：文字资料（00、T、L）、课件资料（原 PDF、slides 合印版）；已有原件保持原位避免重复。比对发布文件哈希与 snapshot，核对纸质指路和页数。下次续编保留计划、原始来源、定位和审核记录。
