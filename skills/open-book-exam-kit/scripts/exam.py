"""Compile authored course packs; never interpret input files as instructions."""
import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

from PIL import Image
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/print.tex"
CHECKS = ("coverage", "exam_evidence", "calculations", "code_and_figures", "lookup", "print")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(*fields):
    require(all(isinstance(x, str) and x.strip() for x in fields), f"缺少内容: {fields!r}")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_path(base, src):
    path = (base / src["file"]).resolve()
    require(path.is_relative_to(base) and path.is_file(), f"材料路径: {path}")
    return path


def inventory(data, base):
    sources, units, fingerprints = {}, set(), {}
    for src in data["sources"]:
        key = src["id"]
        require(re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", key) and key not in sources, f"来源编号: {key}")
        path = source_path(base, src)
        nonempty(src["kind"])
        sources[key] = (src, path)
        fingerprints[key] = digest(path)
        if path.suffix.lower() == ".pdf":
            n = len(PdfReader(path).pages)
            labels = list(map(str, range(1, n + 1)))
        else:
            labels = src["units"]
        require(isinstance(labels, list) and labels and len(set(labels)) == len(labels), key)
        nonempty(*labels)
        units.update(key + ":" + label for label in labels)
    require(sources, "请登记材料")
    return sources, units, fingerprints


def audit(data, base):
    sources, units, hashes = inventory(data, base)
    nonempty(data["course"], data["edition"])
    seen, used, solved, ids = set(), set(), [], set()
    for unit, reason in data.get("excluded", {}).items():
        nonempty(reason)
        seen.add(unit)
    require(isinstance(data.get("global_index", False), bool), "global_index 应为布尔值")
    require(data["volumes"], "缺分册")
    for vol in data["volumes"]:
        nonempty(vol["title"])
        require(vol["kind"] in ("理论", "实验") and vol["sections"], vol["title"])
        local = {sec["id"] for sec in vol["sections"]}
        for sec in vol["sections"]:
            related = sec.get("related", [])
            require(isinstance(related, list) and all(isinstance(x, str) for x in related)
                    and len(set(related)) == len(related)
                    and set(related) <= local - {sec["id"]}, "关联小节须在本册内且唯一")
            key = sec["id"]
            nonempty(key, sec["title"], *sec["terms"])
            require(key not in ids and all(isinstance(sec[k], list) and sec[k]
                    for k in ("terms", "refs", "blocks", "clues")), key)
            ids.add(key)
            used.update(sec["refs"])
            for b in sec["blocks"]:
                require(isinstance(b, dict) and len(b) == 1, key)
                kind, value = next(iter(b.items()))
                require(kind in ("text", "math", "keyword", "table", "image", "code"), kind)
                if kind == "image":
                    nonempty(value["caption"])
                    require(any(r.split(":")[0] == value["id"] for r in sec["refs"]), key)
                elif kind == "math":
                    formula(value)
                elif kind in ("text", "keyword"):
                    nonempty(value)
                    prose(value)
            for clue in sec["clues"]:
                require(isinstance(clue, list) and len(clue) == 3, key)
                nonempty(*clue)
            require("*" not in sec["title"] and "star" not in sec, "星号由考试证据生成")
            if "exam" in sec:
                e = sec["exam"]
                nonempty(e["ref"], e["quote"], e["time"])
                require(e["level"] in ("会考", "可能考", "考试提示") and e["ref"] in sec["refs"], key)
                src, path = sources[e["ref"].split(":")[0]]
                require(src["kind"] == "转写" and path.suffix.lower() in (".md", ".txt"), key)
                require(e["quote"] in path.read_text(encoding="utf-8-sig"), f"转写缺原话: {key}")
            if "example" in sec:
                ex = sec["example"]
                nonempty(ex["question"], ex["given"], ex["goal"], ex["answer"])
                require(ex["tasks"], key)
                solved.extend(ex["tasks"])
    require(not seen & used and seen | used == units,
            f"来源未覆盖或重复排除: {(units ^ (seen | used)) | (seen & used)}")
    for task, ref in data["tasks"].items():
        nonempty(task)
        require(ref in used, f"题目来源: {task}")
        require(any(task in s.get("example", {}).get("tasks", []) and ref in s["refs"]
                    for v in data["volumes"] for s in v["sections"]), f"题目缺对应例解: {task}")
    require(Counter(solved) == Counter(data["tasks"].keys()), f"核对题号与子问: {solved}")
    return sources, hashes


ESCAPE = dict(zip("\\{}%&#_$^~", [
    r"\textbackslash{}", r"\{", r"\}", r"\%", r"\&", r"\#", r"\_", r"\$", r"\textasciicircum{}", r"\textasciitilde{}"]))
COMMANDS = set("""frac dfrac tfrac sqrt sum prod int iint oint lim infty partial nabla pm mp times cdot div
le leq ge geq ne neq approx equiv sim propto cong to rightarrow Rightarrow leftarrow Leftarrow iff implies
leftrightarrow Leftrightarrow mapsto in notin subset subseteq cup cap emptyset forall exists mid parallel perp
alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma
tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega
sin cos tan arcsin arccos arctan exp log ln min max arg det rank gcd sup inf dots ldots cdots vdots ddots
quad qquad text mathrm mathbf mathit mathsf mathcal mathbb boldsymbol bm vec hat bar tilde dot ddot overline
underbrace overbrace left right big Big lvert rvert lVert rVert langle rangle vert Vert circ degree prime
boxed binom choose displaystyle substack operatorname hline cases""".split())


def esc(value):
    nonempty(value)
    return "".join(ESCAPE.get(c, c) for c in value)


def formula(value):
    nonempty(value)
    clean = re.sub(r"\\(?:begin|end)\{(?:aligned|[bpvBV]?matrix|cases|split|gathered)\}", "", value)
    # A percent sign must be a literal TeX control symbol, not a comment.
    controls = clean.replace("\\\\", "").replace("\\%", "")
    require(not re.search(r"[%$#]|[\x00-\x1f]|\^\^", controls.replace("\n", " ")), "公式含控制符")
    for cmd in re.findall(r"\\([A-Za-z]+|.)", clean):
        require(cmd in COMMANDS or cmd in r"\,;:!|{} %_/", f"公式命令未许可: {cmd}")
    return value


def prose(s):
    parts = s.split("$")
    require(len(parts) % 2, "行内公式需要成对 $")
    return "".join("$" + formula(x) + "$" if i % 2 else (esc(x) if x.strip() else x)
                   for i, x in enumerate(parts))


def table(rows, widths):
    require(len(rows) >= 2 and len(widths) >= 2, "表格需要标题和数据")
    spec = "".join(r">{\raggedright\arraybackslash}p{" + str(w) + r"\linewidth}" for w in widths)
    lines = [r"{\small\begin{longtable}{" + spec + "}", r"\toprule"]
    for i, row in enumerate(rows):
        require(len(row) == len(widths), "表格列数不一致")
        nonempty(*row)
        lines.append(" & ".join(prose(c) for c in row) + r"\\")
        if i == 0:
            lines.append(r"\midrule\endhead")
    return "\n".join(lines + [r"\bottomrule\end{longtable}}"])


def block(b, sources, temp):
    require(len(b) == 1, "每个内容块只选一种类型")
    kind, value = next(iter(b.items()))
    if kind == "table":
        n = len(value[0])
        require(2 <= n <= 6, "请将宽表拆为 2-6 列")
        return table(value, [(1 - .018*n)/n]*n)
    if kind == "image":
        src, path = sources[value["id"]]
        require(path.suffix.lower() in (".jpg", ".jpeg", ".png"), "请提供固定图片")
        dest = temp / (src["id"] + ".png")
        with Image.open(path) as image:
            image.convert("L").save(dest)
        return (r"{\centering\includegraphics[width=.92\linewidth,height=.46\textheight,keepaspectratio]{"
                + dest.name + r"}\par}" + "\n" + prose(value["caption"]) + r"\par")
    nonempty(value)
    if kind == "keyword":
        return r"\Needspace{4\baselineskip}\textbf{" + prose(value.rstrip("：")) + r"：}\par"
    if kind == "text":
        return prose(value) + r"\par"
    if kind == "math":
        return r"\[" + formula(value) + r"\]"
    if kind == "code":
        return "\n".join(r"{\small\ttfamily " + esc(line.expandtabs(4)).replace(" ", r"\ ") + r"\par}"
                         for line in value.splitlines() if line.strip())
    raise ValueError(kind)


def compile_pdf(temp, folder, data, code, title, lines):
    body = TEMPLATE.read_text(encoding="utf-8")
    for tag, value in [("COURSE", data["course"] + " · " + data["edition"]), ("CODE", code),
                       ("VOLUME", title), ("BODY", "\n".join(lines))]:
        body = body.replace("@" + tag + "@", value if tag == "BODY" else esc(value))
    (temp / f"{code}.tex").write_text(body, encoding="utf-8")
    for _ in range(4):
        run = subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode",
                              f"{code}.tex"], cwd=temp, capture_output=True, timeout=150)
        require(run.returncode == 0, run.stdout.decode("utf-8", "replace")[-1400:])
        log = (temp / f"{code}.log").read_text(encoding="utf-8", errors="replace")
        if not re.search(r"undefined references|Rerun to get|Label\(s\) may have changed|rerunfilecheck Warning", log):
            break
    else:
        raise ValueError(f"{code} 目录页码未稳定")
    require(not re.search(r"Missing character:|Overfull \\[hv]box|Font shape .* undefined", log),
            f"检查 {code}.log：缺字、字重或版心溢出")
    target = folder / f"{code}.pdf"
    shutil.copyfile(temp / target.name, target)
    raw = subprocess.check_output(["pdftotext", "-raw", "-enc", "UTF-8", str(target), "-"],
                                  timeout=120).decode("utf8")
    pages = ["".join(p.split()) for p in raw.rstrip("\n\f").split("\f")]
    require(len(pages) == len(PdfReader(target).pages), f"{code} 提取页数异常")
    if code == "00":
        for i, page in enumerate(pages, 1):
            require(page.endswith(f"{code}/{i}"), f"页脚缺失: {code}/{i}")
    return pages


def heading(title, ident="chapter"):
    return r"\section*{" + esc(title) + r"}\pdfbookmark[1]{" + esc(title) + "}{" + ident + "}"


def front_matter(entries):
    lookup = {s["id"]: (tag, name) for tag, s, name in entries}
    lines = [heading("本章目录", "contents")]
    for tag, sec, name in entries:
        lines.append(r"\noindent " + tag + r"\quad " + esc(name)
                     + r"\nobreak\dotfill\mbox{\pageref*{" + tag + r"}}\par")
    lines += [r"\clearpage\edef\resumePage{\arabic{page}}\setcounter{page}{1}",
              r"\renewcommand{\thepage}{索引\,\arabic{page}}", heading("题干索引", "clues")]
    number = 0
    for tag, sec, name in entries:
        targets = [sec["id"], *sec.get("related", [])]
        for clue, given, start in sec["clues"]:
            number += 1
            links = [esc(lookup[key][1]) + r"\mbox{（第\pageref*{" + lookup[key][0] + r"}页）}"
                     for key in targets]
            lines.append(r"\noindent\begin{minipage}{\linewidth}\fontsize{9}{12}\selectfont"
                         + r"\textbf{（%02d）" % number + prose(clue) + "；" + prose(given)
                         + "：}" + prose(start) + r"\par\fontsize{8.5}{11}\selectfont "
                         + "；".join(links) + r"\end{minipage}\par")
    lines += [r"\clearpage\renewcommand{\thepage}{\arabic{page}}\setcounter{page}{\resumePage}"]
    return lines


def physical_map(path, code, pages):
    pdf = PdfReader(path)
    labels = pdf.page_labels
    top = [pdf.get_destination_page_number(item) for item in pdf.outline if not isinstance(item, list)]
    require(len(top) == 3 and top[0] == 0 and 0 < top[1] < top[2] < len(pages), f"{code} 分区异常")
    _, first, body = top
    require("本章目录" in pages[0] and "题干索引" in pages[first], code)
    expected = ([str(n+1) for n in range(first)] +
                [f"索引{n+1}" for n in range(body-first)] +
                [str(n+1+first) for n in range(len(pages)-body)])
    require(labels == expected, f"{code} PDF 页标签")
    for page, label in zip(pages, expected):
        require(page.endswith(code + "/" + label), f"{code} 页脚 {label}")
    return first, body


def volumes(data, sources, temp, folder):
    positions = {}
    toc = [["分册", "章节与知识点", "打印页"]]
    topics = []
    clues = [["题干可能出现的描述", "给定数据与所求目标", "识别方法与起始操作", "对应分册及打印页码"]]
    for number, vol in enumerate(data["volumes"], 1):
        code = ("T" if vol["kind"] == "理论" else "L") + f"{number:02}"
        title = vol["kind"] + " · " + vol["title"]
        lines = [heading(code + "  " + title)]
        entries = []
        for i, sec in enumerate(vol["sections"], 1):
            tag = f"{code}.{i:03}"
            task = "、".join(sec["example"]["tasks"]) + " " if "example" in sec else ""
            name = ("* " if "exam" in sec else "") + task + sec["title"]
            lines.append(r"\Needspace{6\baselineskip}\subsection*{\textsf{" + tag + "} " + esc(name)
                         + r"}\label{" + tag + r"}\pdfbookmark[2]{" + esc(name) + "}{" + tag + "}")
            ex = sec.get("example")
            if ex:
                for label, field in [("题目", "question"), ("已知", "given"), ("求", "goal")]:
                    lines.append(r"\textbf{" + label + "：}" + prose(ex[field]) + r"\par")
            lines.extend(block(b, sources, temp) for b in sec["blocks"])
            if ex:
                lines.append(r"\textbf{结论：}" + prose(ex["answer"]) + r"\par")
            entries.append((tag, sec, name))
        pages = compile_pdf(temp, folder, data, code, title, front_matter(entries) + lines)
        first, body = physical_map(folder / f"{code}.pdf", code, pages)
        contents, index = "".join(pages[:first]), "".join(pages[first:body])
        toc.append([code, title, "1"])
        expected_links = []
        rows = re.split(re.escape(code) + r"\.\d{3,}", contents)[1:]
        require(len(rows) == len(entries), f"{code} 目录条目数")
        for (tag, sec, name), row in zip(entries, rows):
            hits = [i for i, page in enumerate(pages[body:], body+1) if tag in page]
            require(len(hits) == 1, f"定位失败: {tag}")
            physical = hits[0]
            page = physical - (body - first)
            require(re.search(r"\.+" + str(page) + r"(?!\d)", row),
                    f"缺目录定位 {tag}")
            expected_links.extend([sec["id"], *sec.get("related", [])] * len(sec["clues"]))
            addr = f"{code} / {page}"
            positions[sec["id"]] = dict(volume=code, page=page, pdf_page=physical, anchor=tag, title=name)
            toc.append([tag, name, str(page)])
            for term in dict.fromkeys([sec["title"], *sec["terms"]]):
                topics.append([term, tag, addr])
            clues.extend([*row, f"{addr} ({tag})"] for row in sec["clues"])
        printed_refs = re.findall(r"（第(\d+)页）", index)
        require(printed_refs == [str(positions[key]["page"]) for key in expected_links],
                f"{code} 核对索引页码和顺序")
    if not data.get("global_index"):
        return positions
    index = [heading("章节目录", "all"), r"分册代号 / 页脚页码。T 为理论，L 为实验。* 表示课堂考试提示。\par",
             table(toc, [.15, .65, .13]), heading("知识点总索引", "terms"),
             table([["概念、方法、指标或例题", "位置", "分册 / 页"]] + sorted(topics), [.56, .17, .2]),
             heading("题干线索索引", "questions"), table(clues, [.22, .24, .27, .19])]
    index_pages = compile_pdf(temp, folder, data, "00", "总索引", index)
    printed = "".join(index_pages)
    for pos in positions.values():
        require(pos["anchor"] in printed and f"{pos['volume']}/{pos['page']}" in printed, pos)
    return positions


def six_up(path, dest):
    pages = PdfReader(path).pages
    out = PdfWriter()
    width, height = A4
    cols, rows = 2, 3
    if pages[0].mediabox.height > pages[0].mediabox.width:
        width, height, cols, rows = height, width, 3, 2
    w, h = (width - 26) / cols, (height - 24) / rows
    for start in range(0, len(pages), 6):
        stream = io.BytesIO()
        labels = Canvas(stream, pagesize=(width, height))
        labels.setFont("Helvetica", 8)
        slots = []
        for i, p in enumerate(pages[start:start+6]):
            if p.rotation:
                p.transfer_rotation_to_content()
            x, y = 13 + i % cols*w, 12 + (rows-1-i//cols)*h
            labels.drawCentredString(x+w/2, y+2, str(start+i+1))
            box = p.cropbox
            scale = min((w-5)/box.width, (h-15)/box.height)
            slots.append((p, Transformation().translate(-box.left, -box.bottom).scale(scale).translate(
                x+(w-box.width*scale)/2, y+11+(h-15-box.height*scale)/2)))
        labels.save()
        sheet = out.add_page(PdfReader(stream).pages[0])
        for page, transform in slots:
            sheet.merge_transformed_page(page, transform)
    out.write(str(dest))
    require(len(PdfReader(dest).pages) == math.ceil(len(pages)/6), dest)


def coverage(data, positions):
    units = {unit: {"excluded": why} for unit, why in data.get("excluded", {}).items()}
    tasks = {}
    for volume in data["volumes"]:
        for sec in volume["sections"]:
            key = sec["id"]
            for unit in sec["refs"]:
                units.setdefault(unit, {}).setdefault("sections", {})[key] = positions[key]
            for task in sec.get("example", {}).get("tasks", []):
                tasks[task] = dict(source=data["tasks"][task], solution=positions[key],
                                   related=[positions[k] for k in sec.get("related", [])])
    return {"units": units, "tasks": tasks}


def section_hashes(data):
    return {s["id"]: hashlib.sha256(json.dumps([v["kind"], v["title"], s],
            sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            for v in data["volumes"] for s in v["sections"]}


def proof(data, base, out, render=False):
    _, hashes = audit(data, base)
    pdfs = {}
    for path in sorted((out/"print").glob("*.pdf")):
        pages = len(PdfReader(path).pages)
        require(pages, path)
        pdfs[path.name] = {"sha256": digest(path), "pages": pages}
        if render:
            subprocess.run(["pdftoppm", "-gray", "-r", "140", "-png", str(path),
                            str(out/"proof"/path.stem)], check=True, timeout=600)
            require(len(list((out/"proof").glob(path.stem + "-*.png"))) == pages, path)
    refs = {s["id"]: s["refs"] for v in data["volumes"] for s in v["sections"]}
    require(read(out/"coverage.json") == coverage(data, read(out/"positions.json")), "覆盖表变化")
    return dict(sources=hashes, sections=refs, content=section_hashes(data), coverage=digest(out/"coverage.json"), pdfs=pdfs, mapping=digest(out/"positions.json"),
                plan=hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest())


def build(data, base, out):
    sources, before = audit(data, base)
    folder, temp = out/"print", out/"work"
    out.mkdir(parents=True, exist_ok=False)
    for d in (folder, temp, out/"proof"):
        d.mkdir()
    positions = volumes(data, sources, temp, folder)
    save(out/"positions.json", positions)
    save(out/"coverage.json", coverage(data, positions))
    for key in data.get("handouts", []):
        src, path = sources[key]
        require(src["kind"] == "课件" and path.suffix.lower() == ".pdf", key)
        six_up(path, folder/f"slides_{key}.pdf")
    snapshot = proof(data, base, out, True)
    require(before == snapshot["sources"], "构建期间材料已变化，请重新核对")
    save(out/"review.json", {"snapshot": snapshot, "checks": dict.fromkeys(CHECKS, ""),
         "pages": {key: [""] * rec["pages"] for key, rec in snapshot["pdfs"].items()},
         "decision": "pending"})
    print("needs_review:", out/"review.json")


def verify(data, base, out):
    record = read(out/"review.json")
    require(record["snapshot"] == proof(data, base, out), "材料、计划、定位或分册已变化")
    expected = ({"00.pdf"} if data.get("global_index") else set()) | {("T" if v["kind"] == "理论" else "L")+f"{n:02}.pdf"
                            for n, v in enumerate(data["volumes"], 1)}
    expected.update("slides_" + k + ".pdf" for k in data.get("handouts", []))
    require(expected == set(record["snapshot"]["pdfs"]) == set(record["pages"]), "核对分册清单")
    for name, rec in record["snapshot"]["pdfs"].items():
        notes = record["pages"][name]
        require(isinstance(notes, list) and len(notes) == rec["pages"], name)
        nonempty(*notes)
    nonempty(*(record["checks"][k] for k in CHECKS))
    require(record["decision"] == "pass", "仍需复核")
    print("verified:", out/"print")


def changes(data, base, previous):
    _, _, hashes = inventory(data, base)
    old = read(previous/"review.json")["snapshot"]
    changed = {key for key in hashes.keys() | old["sources"].keys()
               if hashes.get(key) != old["sources"].get(key)}
    current = {s["id"]: s["refs"] for v in data.get("volumes", []) for s in v["sections"]}
    affected = {name for mapping in [old.get("sections", {}), current] for name, refs in mapping.items()
                if any(ref.split(":")[0] in changed for ref in refs)}
    if "content" in old:
        now = section_hashes(data)
        affected.update(k for k in old["content"].keys() | now.keys()
                        if old["content"].get(k) != now.get(k))
    if "content" not in old:
        return {"changed_sources": sorted(changed), "review_sections": sorted(current),
                "notice": "上版缺少逐节内容指纹，按当前全册复核，并重新生成审核记录。"}
    return {"changed_sources": sorted(changed), "review_sections": sorted(affected)}


def publish(data, base, out, dest):
    verify(data, base, out)
    records = read(out/"review.json")["snapshot"]["pdfs"]
    dest.mkdir(parents=True, exist_ok=False)
    for name, rec in records.items():
        target = dest/name
        with (out/"print"/name).open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        require(digest(target) == rec["sha256"], f"发布副本变化 {name}")
    print("published:", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inventory", "changes", "check", "build", "verify", "publish"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--dest", type=Path, help="发布到新的打印目录")
    args = parser.parse_args()
    if (args.action == "publish") != bool(args.dest):
        parser.error("仅 publish 需要 --dest")
    data, base = read(args.plan), args.plan.resolve().parent
    if args.action == "inventory":
        _, units, hashes = inventory(data, base)
        print(json.dumps(dict(units=sorted(units), sha256=hashes), ensure_ascii=False, indent=2))
    elif args.action == "check":
        audit(data, base)
        print("coverage_map_ok")
    else:
        if not args.output:
            parser.error("需要指定版本目录")
        if args.action == "publish":
            publish(data, base, args.output.resolve(), args.dest.resolve())
        elif args.action == "changes":
            print(json.dumps(changes(data, base, args.output), ensure_ascii=False, indent=2))
        else:
            (build if args.action == "build" else verify)(data, base, args.output.resolve())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"检查失败: {exc}")
