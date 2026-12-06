# -*- coding: utf-8 -*-
"""Assemble the JAMIA submission folder: outputs/submission/JAMIA投稿文件/.

Contents (ScholarOne upload set):
  manuscript_JAMIA.docx            main document (rebuilt fresh from manuscript.jamia.md)
  cover_letter_JAMIA.docx          rendered from cover_letter_JAMIA.md
  supplementary_material_S1-S7.docx  rendered from outputs/submission/supplementary.md
  figure1..figure5 .tiff           600-dpi print TIFFs copied from outputs/figures/
  DECIDE-AI_checklist.docx         copied from outputs/submission/bmj_dh/
  00_README_投稿清单.md            local upload mapping (not for upload)

TIFFs are gitignored (too large for GitHub); the committed folder holds the
docx set and this script. Rebuild everything with:
    .venv\\Scripts\\python.exe scripts\\build_jamia_docx.py
    .venv\\Scripts\\python.exe scripts\\build_jamia_pkg.py
"""
import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Mm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_jamia_docx import CITE, TOKEN, add_inline, iter_segments, set_run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT / "outputs" / "submission"
PKG = SUB / "JAMIA投稿文件"
FIG = ROOT / "outputs" / "figures"
ASCII, EA = "Times New Roman", "宋体"


def new_doc_plain():
    """A4 document without line numbers (letters / supplementary)."""
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.top_margin = s.bottom_margin = Mm(25.4)
    s.left_margin = s.right_margin = Mm(31.7)
    style = d.styles["Normal"]
    style.font.name = ASCII
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), EA)
    return d


def add_table(doc, rows, cell_size=10.0):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    if not cells:
        return
    t = doc.add_table(rows=len(cells), cols=len(cells[0]))
    # publication three-line style
    tbl_pr = t._tbl.tblPr
    borders = tbl_pr.makeelement(qn("w:tblBorders"), {})
    for tag, val, sz in (("top", "single", "12"), ("left", "none", "0"),
                         ("bottom", "single", "12"), ("right", "none", "0"),
                         ("insideH", "none", "0"), ("insideV", "none", "0")):
        borders.append(borders.makeelement(
            qn(f"w:{tag}"), {qn("w:val"): val, qn("w:sz"): sz,
                             qn("w:color"): "000000", qn("w:space"): "0"}))
    look = tbl_pr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(borders)
    else:
        tbl_pr.append(borders)
    for cell in t.rows[0].cells:
        tc_pr = cell._tc.get_or_add_tcPr()
        tc_borders = tc_pr.makeelement(qn("w:tcBorders"), {})
        tc_borders.append(tc_borders.makeelement(
            qn("w:bottom"), {qn("w:val"): "single", qn("w:sz"): "6",
                             qn("w:color"): "000000", qn("w:space"): "0"}))
        tc_pr.append(tc_borders)
    row_pr = t.rows[0]._tr.get_or_add_trPr()
    row_pr.append(row_pr.makeelement(qn("w:cantSplit"), {qn("w:val"): "true"}))
    row_pr.append(row_pr.makeelement(qn("w:tblHeader"), {qn("w:val"): "true"}))
    for row in t.rows[1:]:
        row_pr = row._tr.get_or_add_trPr()
        row_pr.append(row_pr.makeelement(qn("w:cantSplit"), {qn("w:val"): "true"}))
    for i, row in enumerate(cells):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.1
            add_inline(doc, p, val, size=cell_size, base_bold=(i == 0))
    doc.add_paragraph()


def render_md(md_text, out_path, *, size=12, spacing=1.5, heading_sizes=(14, 12, 11),
              first_h1_centered=True, cell_size=10.0):
    """Generic md -> docx renderer (headings, paragraphs, bullets, tables, code)."""
    doc = new_doc_plain()
    seen_h1 = False

    def para(txt, indent=False):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = spacing
        pf.space_after = Pt(6)
        if indent:
            pf.first_line_indent = Pt(24)
        add_inline(doc, p, txt, size=size)
        return p

    def heading(txt, level):
        nonlocal seen_h1
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.3
        pf.space_before = Pt(12 if level == 1 else 10)
        pf.space_after = Pt(4)
        if level == 1 and first_h1_centered and not seen_h1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        seen_h1 = True
        add_inline(doc, p, txt, size=heading_sizes[level - 1], base_bold=True)
        pPr = p._p.get_or_add_pPr()
        pPr.append(pPr.makeelement(qn("w:outlineLvl"), {qn("w:val"): str(level - 1)}))

    def code_block(code):
        for line in code.splitlines() or [""]:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.0
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.left_indent = Pt(18)
            r = p.add_run(line if line.strip() else " ")
            set_run(r, size=8.5)
            r.font.name = "Courier New"
            r._element.get_or_add_rPr().get_or_add_rFonts().set(
                qn("w:eastAsia"), "Courier New")
        doc.add_paragraph()

    blocks = []
    for kind, content in iter_segments(md_text):
        if kind == "code":
            code_block(content)
            continue
        body = "\n".join(l for l in content.splitlines()
                         if not l.strip().startswith(">"))
        blocks.extend(b for b in re.split(r"\n\s*\n", body) if b.strip())
    for b in blocks:
        raw_lines = b.splitlines()
        if all(l.lstrip().startswith("|") for l in raw_lines if l.strip()):
            add_table(doc, raw_lines, cell_size=cell_size)
            continue
        for ln in raw_lines:
            s = ln.strip()
            if not s or s == "---":
                continue
            if s.startswith("### "):
                heading(s[4:], 3)
            elif s.startswith("## "):
                heading(s[3:], 2)
            elif s.startswith("# "):
                heading(s[2:], 1)
            elif s.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.line_spacing = spacing
                add_inline(doc, p, s[2:], size=size)
            else:
                para(s)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"[docx] {out_path} ({out_path.stat().st_size:,} bytes)")


README = """# JAMIA 投稿文件清单（本文件仅本地参考，不上传）

投稿系统：ScholarOne（mc.manuscriptcentral.com/jamia）· Article type: **Research and Applications** · 单盲评审（作者信息在正文内，无需匿名稿）。

| 文件 | ScholarOne 上传位置 | 说明 |
|---|---|---|
| manuscript_JAMIA.docx | Main Document | 匿名版正文（作者信息已移至 title page；含摘要五段式 250 词、正文 3,993 词、4 张三线表、图注、58 条参考文献） |
| title_page_JAMIA.docx | Title Page（如系统要求单独上传） | 7 位作者、共同第一作者与通讯作者标注、联系方式、声明摘要 |
| cover_letter_JAMIA.docx | Cover Letter | 投稿信；系统若只收文本，可从 cover_letter_JAMIA.md 复制粘贴 |
| supplementary_material_S1-S7.docx | Supplementary Material (File 1) | 英文翻译版（S1 混淆矩阵 / S2 旗舰档 / S3 病例报告 / S4 运行耗时 / S5 仲裁提示词 / S6 专家盲评 / S7 患者教育）；中文逐字稿原件存于仓库（outputs/demo_cases/ 与 demo_cases/patient_edu/） |
| figure1_architecture.tiff | Figures | 600 dpi |
| figure2_performance.tiff | Figures | 600 dpi（2026-11-27 修复 B 面板标注重叠后的最新版） |
| figure3_expert_agreement.tiff | Figures | 600 dpi |
| figure4_demo_case.tiff | Figures | 600 dpi |
| figure5_reasoning_trace.tiff | Figures | 600 dpi |
| references_JAMIA.ris | 本地 EndNote 导入（不上传） | 58 条文献的 RIS 库，全部经 Crossref/PubMed/arXiv/DataCite 核验（PMID 已附）；EndNote: File → Import → File → Import Option 选 RefMan RIS |
| references_in_text_order.docx | 本地参考（不上传） | 58 条文献按文中序号排序，含印刷格式、EndNote 标签、PMID |
| manuscript_JAMIA_EndNote_WIP.docx | 本地工作稿（不上传） | 您用 EndNote 插入引文的进行中版本（32 个 EndNote 字段、31 条书目）；投稿请用 manuscript_JAMIA.docx |
| DECIDE-AI_checklist.docx | Reporting checklist（如系统设有该项） | 完成的 DECIDE-AI 报告规范检查单 |

## 投稿前检查

1. 表单逐项填写：Funding = none；Competing interests = none；Data availability（稿内已有，GitHub + Zenodo）。
2. ORCID 关联通讯作者；作者信息核对（XU Zekun, xuzekunurology@163.com）。
3. 参考文献 [22]（EAU 活页指南）的访问日期更新为投稿当日。
4. 矢量图源（SVG/PDF）在 outputs/figures/，编辑部若要求可补交。
5. 重建本文件夹：先跑 scripts/build_jamia_docx.py，再跑 scripts/build_jamia_pkg.py。
"""


TITLE_TEXT = ("QianLieAnHui: development and benchmark validation of a hybrid "
              "rule-engine, knowledge-graph, and large language model arbitration "
              "decision-support agent for the prostate biopsy pathway, against the "
              "ProBIOPSY international consensus")


def build_title_page(out_path):
    """JAMIA title page (single-blind): authors, affiliations, correspondence."""
    doc = new_doc_plain()

    def par(txt, *, bold=False, center=False, size=12, before=0, after=6):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(doc, p, txt, size=size, base_bold=bold)

    par(TITLE_TEXT, bold=True, center=True, size=14, after=12)
    par("Article type: Research and Applications.")
    par("Running title: A hybrid rule engine–knowledge graph–LLM agent for prostate "
        "biopsy decisions.")
    par("")

    # author line (superscripts rendered by add_inline via <sup>...</sup>)
    par("Zekun Xu<sup>1,\\*</sup>, Ting Huang<sup>1,\\*\\*</sup>, Min Ma<sup>1,\\*\\*\\*</sup>, "
        "Yiping Huang<sup>1</sup>, Qing Yang<sup>1</sup>, Peng Sun<sup>1</sup>, "
        "Min Xu<sup>1,#</sup>")
    par("<sup>1</sup> Department of Urology Surgery, Jinhua Central Hospital, 365 Renmin "
        "Road, Jinhua, Zhejiang 321000, P.R. China.")
    par("\\*First author. \\*\\*Co-first author. \\*\\*\\*Co-first author. Zekun Xu, Ting Huang, "
        "and Min Ma contributed equally to the study.")
    par("")

    par("Correspondence to: Min Xu<sup>#</sup>.")
    par("E-mail address: Min Xu: [TO BE COMPLETED AT SUBMISSION]; Telephone number: "
        "[TO BE COMPLETED AT SUBMISSION].")
    par("#Corresponding author. ORCID iD to be linked at submission.")
    par("")
    par("CRediT: Zekun Xu (Conceptualization, Methodology, Software, Formal analysis, "
        "Validation, Visualization, Writing – original draft); Ting Huang (Data curation, "
        "Investigation, Validation, Writing – review & editing); Min Ma (Data curation, "
        "Formal analysis, Investigation, Writing – review & editing); Yiping Huang "
        "(Investigation, Resources, Writing – review & editing); Qing Yang (Investigation, "
        "Data curation); Peng Sun (Validation, Resources); Min Xu (Supervision, Project "
        "administration, Writing – review & editing). All authors approved the final "
        "manuscript and agree to be accountable for all aspects of the work.")
    par("")

    par("Keywords: prostate cancer; prostate biopsy; clinical decision support; large "
        "language model; knowledge graph; retrieval-augmented generation.")
    par("Word counts: abstract 250 / main text 3,993 (Introduction–Conclusions, excl. "
        "tables, captions, legends, references, declarations).")
    par("Funding: this research received no external funding.")
    par("Conflicts of interest: the authors declare no conflicts of interest.")
    par("Data availability: the rule base, dual seed registries, evidence chunks, gold "
        "standard, all 2,240 raw prediction records, residual-error decomposition "
        "artefacts, and evaluation scripts are released with the code repository "
        "(https://github.com/xuzekun6251/probiopsy-rag) and archived on Zenodo.")
    par("Declaration of generative AI and AI-assisted technologies: see the "
        "corresponding section of the manuscript.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"[docx] {out_path} ({out_path.stat().st_size:,} bytes)")


def main():
    import build_jamia_docx  # rebuild the main manuscript fresh

    build_jamia_docx.main()

    PKG.mkdir(parents=True, exist_ok=True)

    # main manuscript + title page + cover letter + supplementary + checklist
    shutil.copy2(build_jamia_docx.OUT, PKG / "manuscript_JAMIA.docx")
    build_title_page(ROOT / "outputs" / "submission" / "jamia" / "title_page_JAMIA.docx")
    shutil.copy2(ROOT / "outputs" / "submission" / "jamia" / "title_page_JAMIA.docx",
                 PKG / "title_page_JAMIA.docx")
    render_md((SUB / "jamia" / "cover_letter_JAMIA.md").read_text(encoding="utf-8"),
              PKG / "cover_letter_JAMIA.docx", size=12, spacing=1.5,
              heading_sizes=(14, 12, 11), first_h1_centered=False)
    render_md((SUB / "supplementary.en.md").read_text(encoding="utf-8"),
              PKG / "supplementary_material_S1-S7.docx", size=11, spacing=1.15,
              heading_sizes=(14, 12, 11), cell_size=9.5)
    src_checklist = SUB / "bmj_dh" / "DECIDE-AI_checklist_BMJ_DH.docx"
    if src_checklist.exists():
        shutil.copy2(src_checklist, PKG / "DECIDE-AI_checklist.docx")
        print(f"[copy] {src_checklist.name} -> DECIDE-AI_checklist.docx")

    # 600-dpi print TIFFs
    for stem in ("figure1_architecture", "figure2_performance",
                 "figure3_expert_agreement", "figure4_demo_case",
                 "figure5_reasoning_trace"):
        src = FIG / f"{stem}.tiff"
        shutil.copy2(src, PKG / src.name)
        print(f"[copy] {src.name}")

    (PKG / "00_README_投稿清单.md").write_text(README, encoding="utf-8")
    print(f"[readme] 00_README_投稿清单.md")

    print(f"\n[pkg] {PKG}")
    for p in sorted(PKG.iterdir()):
        print(f"  {p.name}  ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
