"""Exercise isolated entry, source accounting, imposition and physical print destinations."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

from pypdf import PdfReader
import pytest
from reportlab.pdfgen.canvas import Canvas

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[1]
API = runpy.run_path(str(SKILL/"scripts/exam.py"))


def sample(tmp_path):
    shutil.copytree(SKILL/"assets", tmp_path/"materials")
    return API["read"](tmp_path/"materials/plan.json"), tmp_path/"materials"


def test_offline_entry(tmp_path):
    result = json.loads(subprocess.check_output([
        sys.executable, "-I", "-B", str(ROOT/"start.py"), "--exam", "--course-dir", str(tmp_path)
    ], cwd=tmp_path, encoding="utf-8"))
    assert result["status"] == "package_ok" and result["mode"] == "exam"
    assert all(Path(p).is_file() for p in [*result["read"], result["workflow"], result["build_guide"], result["script"]])
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("problem", ["unit", "task", "star", "clue", "duplicate", "path", "quote", "orphan"])
def test_invalid(tmp_path, problem):
    data, base = sample(tmp_path)
    first, second = data["volumes"][0]["sections"]
    if problem == "unit":
        data["sources"][0]["units"].append("新讲解")
    if problem == "task":
        data["tasks"]["作业2"] = "notes:作业1"
    if problem == "star":
        second["star"] = True
    if problem == "clue":
        second["clues"][0].pop()
    if problem == "duplicate":
        second["example"]["tasks"].append("作业1")
    if problem == "path":
        shutil.copy(base/"course.txt", tmp_path)
        data["sources"][0]["file"] = "../course.txt"
    if problem == "quote":
        first["exam"]["quote"] = "必须考"
    if problem == "orphan":
        second["example"]["tasks"].append("未登记")
    with pytest.raises(ValueError):
        API["audit"](data, base)


def test_pdf_sources_and_six_up(tmp_path):
    data, base = sample(tmp_path)
    src = base/"slides.pdf"
    c = Canvas(str(src), pagesize=(720, 405))
    for i in range(7):
        c.drawString(30, 200, f"Slide-{i+1}")
        c.showPage()
    c.save()
    data["sources"].append({"id": "file", "kind": "课件", "file": src.name})
    data["volumes"][0]["sections"][0]["refs"].extend(f"file:{i}" for i in range(1, 7))
    with pytest.raises(ValueError, match="file:7"):
        API["audit"](data, base)
    data["excluded"] = {"file:7": "封底"}
    API["audit"](data, base)
    API["six_up"](src, tmp_path/"handout.pdf")
    a, b = PdfReader(tmp_path/"handout.pdf").pages
    assert all(f"Slide-{i}" in a.extract_text() for i in range(1, 7))
    assert "Slide-7" in b.extract_text() and "Slide-7" not in a.extract_text()


def test_earlier_snapshot(tmp_path):
    data, base = sample(tmp_path)
    _, _, hashes = API["inventory"](data, base)
    API["save"](tmp_path/"review.json", {"snapshot": {"sources": hashes}})
    result = API["changes"](data, base, tmp_path)
    assert result["notice"] and not result["changed_sources"]
    assert result["review_sections"] == ["code", "example", "variance"]


def test_latex():
    assert API["formula"](r"w=20\%")
    with pytest.raises(ValueError):
        API["formula"](r"w=20%")
    assert API["formula"](r"\begin{pmatrix}1&2\\3&4\end{pmatrix}")
    for value in [r"\input{local}", r"\csname input\endcsname", r"\write18{x}", r"\^^69nput"]:
        with pytest.raises(ValueError):
            API["formula"](value)


@pytest.mark.skipif(not (shutil.which("xelatex") and shutil.which("pdftoppm") and shutil.which("pdftotext")), reason="print toolchain")
def test_print_and_reflow(tmp_path):
    data, base = sample(tmp_path)
    initial = tmp_path/"v1"
    API["build"](data, base, initial)
    assert sorted(x.name for x in (initial/"print").glob("*.pdf")) == ["L02.pdf", "T01.pdf"]
    first = PdfReader(initial/"print/T01.pdf")
    assert first.page_labels == ["1", "索引1", "2"]
    assert [o.title for o in first.outline[:2]] == ["本章目录", "题干索引"]
    position = API["read"](initial/"positions.json")["example"]
    assert position["page"] == 2 and position["pdf_page"] == 3
    task = API["read"](initial/"coverage.json")["tasks"]["作业1"]
    assert task["solution"] == position and task["related"][0]["anchor"] == "T01.001"
    with pytest.raises(ValueError):
        API["verify"](data, base, initial)
    with pytest.raises(FileExistsError):
        API["build"](data, base, initial)
    data["volumes"][0]["sections"][0]["blocks"] += [{"text": "追加来源说明。"}]*44
    data["global_index"] = True
    assert API["changes"](data, base, initial)["review_sections"] == ["variance"]
    out = tmp_path/"v2"
    API["build"](data, base, out)
    page = API["read"](out/"positions.json")["example"]["page"]
    assert page > 2
    toc = "".join("".join(p.extract_text().split()) for p in PdfReader(out/"print/00.pdf").pages)
    assert f"T01/{page}(T01.002)" in toc
    record = API["read"](out/"review.json")
    record["decision"] = "pass"
    record["checks"] = dict.fromkeys(record["checks"], "fixture")
    record["pages"] = {k: ["fixture"]*len(v) for k, v in record["pages"].items()}
    API["save"](out/"review.json", record)
    dest = tmp_path/"ready"
    API["publish"](data, base, out, dest)
    assert sorted(x.name for x in dest.iterdir()) == sorted(record["pages"])
    with pytest.raises(FileExistsError):
        API["publish"](data, base, out, dest)
    assert not API["changes"](data, base, out)["changed_sources"]
    source = base/"lecture.txt"
    old = source.read_bytes()
    source.write_bytes(old + b"\n")
    assert API["changes"](data, base, out) == {"changed_sources": ["talk"], "review_sections": ["variance"]}
    with pytest.raises(ValueError, match="变化"):
        API["verify"](data, base, out)
    source.write_bytes(old)
    with (out/"print/T01.pdf").open("ab") as stream:
        stream.write(b"\n")
    with pytest.raises(ValueError, match="变化"):
        API["verify"](data, base, out)


def test_related_scope(tmp_path):
    data, base = sample(tmp_path)
    for invalid in (["code"], ["missing"], ["variance"], ["example", "example"]):
        data["volumes"][0]["sections"][0]["related"] = invalid
        with pytest.raises(ValueError, match="关联小节"):
            API["audit"](data, base)


@pytest.mark.skipif(not all(shutil.which(k) for k in ("xelatex", "pdftoppm", "pdftotext")), reason="print toolchain")
def test_long_sections(tmp_path):
    data, base = sample(tmp_path)
    sections = data["volumes"][0]["sections"]
    sections.extend(dict(id=f"x{i}", title=f"方法比较与适用范围 {i}", refs=["notes:定义"],
                         terms=["比较"], clues=[["已知若干观测值", "求差异", "比较测量条件"]],
                         blocks=[{"text": "对比单位和样本量。"}]) for i in range(65))
    dest = tmp_path/"pack"
    dest.mkdir()
    sources, _ = API["audit"](data, base)
    data["volumes"] = data["volumes"][:1]
    positions = API["volumes"](data, sources, tmp_path, dest)
    pdf = PdfReader(dest/"T01.pdf")
    first = positions["variance"]
    assert first["page"] >= 3 and first["pdf_page"] - first["page"] >= 2
    for pos in positions.values():
        assert pdf.page_labels[pos["pdf_page"]-1] == str(pos["page"])
