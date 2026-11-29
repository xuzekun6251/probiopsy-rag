# -*- coding: utf-8 -*-
"""Build the in-text-order reference list (1-58) for EndNote insertion.

Sources of truth: manuscript.jamia.md (printed citation lines) and
references_JAMIA.ris (EndNote labels, titles, journals, PMIDs).
Output: outputs/submission/JAMIA投稿文件/references_in_text_order.docx
"""
import io
import re
import shutil
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_jamia_pkg import render_md  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "outputs/paper/manuscript.jamia.md"
RIS = ROOT / "outputs/submission/jamia/references_JAMIA.ris"
OUT = ROOT / "outputs/submission/JAMIA投稿文件/references_in_text_order.docx"

# printed citation lines
lines = MD.read_text(encoding="utf-8").splitlines()
refs = {}
for l in lines[lines.index("## References"):]:
    m = re.match(r"^(\d+)\.\s+(.*)$", l)
    if m:
        refs[int(m.group(1))] = m.group(2).strip()

# RIS records
ris = RIS.read_text(encoding="utf-8-sig").split("ER  -")
lib = {}
for blk in ris:
    tag = re.search(r"ID  - jamia-ref-(\d+)", blk)
    if not tag:
        continue
    n = int(tag.group(1))
    jf = re.search(r"JF  - (.*)", blk)
    ti = re.search(r"TI  - (.*)", blk)
    au = re.search(r"AU  - (.*)", blk)
    pm = re.search(r"PMID: (\d+)", blk)
    py = re.search(r"PY  - (\d{4})", blk)
    lib[n] = {"journal": jf.group(1).strip() if jf else "",
              "title": ti.group(1).strip() if ti else "",
              "first_author": au.group(1).split(",")[0].strip() if au else "",
              "pmid": pm.group(1) if pm else "",
              "year": py.group(1) if py else ""}

assert sorted(refs) == list(range(1, 59)) and sorted(lib) == list(range(1, 59))

rows = []
for n in range(1, 59):
    pm = lib[n]["pmid"] or "—"
    rows.append(f"| {n} | {refs[n]} | jamia-ref-{n:02d} | {pm} |")

md = ["# References in text order (1–58) — EndNote insertion guide", "",
      "Numbering matches the first-appearance order of citations in the "
      "manuscript. Import `references_JAMIA.ris` into EndNote (File → Import → "
      "File → Import Option: **RefMan RIS**); every record carries the label "
      "`jamia-ref-01` … `jamia-ref-58` in its Label field, so you can search "
      "EndNote by label, title, or author and insert the matching entry.", "",
      "| # | Reference (as printed in the manuscript) | EndNote label | PMID |",
      "|---|---|---|---|"] + rows

OUT.parent.mkdir(parents=True, exist_ok=True)
render_md("\n".join(md), OUT, size=10.5, spacing=1.15,
          heading_sizes=(14, 12, 11), cell_size=9.0)

# keep the package copy of the RIS in sync with the freshly regenerated one
shutil.copy2(RIS, OUT.parent / "references_JAMIA.ris")
from build_jamia_pkg import README  # noqa: E402

(OUT.parent / "00_README_投稿清单.md").write_text(README, encoding="utf-8")

print("\n== compact list for chat ==")
for n in range(1, 59):
    L = lib[n]
    t = L["title"]
    t = (t[:72] + "…") if len(t) > 72 else t
    print(f"{n:2d}. {L['first_author']} {L['year']} · {L['journal']} · {t} "
          f"· jamia-ref-{n:02d}" + (f" · PMID {L['pmid']}" if L["pmid"] else ""))
