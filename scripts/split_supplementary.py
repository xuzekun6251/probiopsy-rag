# -*- coding: utf-8 -*-
"""Split the supplementary material into seven standalone Word files (S1-S7),
each stating where it is cited in the manuscript.

Input : outputs/submission/supplementary.en.md
Output: outputs/submission/JAMIA投稿文件/补充材料_S1-S8/
        S1_….docx … S7_….docx + 00_INDEX_对应位置.docx/.md

Rebuild with:
    .venv\\Scripts\\python.exe scripts\\split_supplementary.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_jamia_pkg import render_md  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs/submission/supplementary.en.md"
OUT = ROOT / "outputs/submission/JAMIA投稿文件/补充材料_S1-S8"

# where each item is cited in manuscript.jamia.md (verified 2026-12-05 by
# grepping every "Supplementary" mention and its enclosing section heading;
# renumbered to first-citation order)
LOCATIONS = {
    1: ("Methods — \"System architecture\", Layer 1 (deterministic rule engine); "
        "referred to in the text as Supplementary Table S1."),
    2: ("Methods — \"System architecture\", Layer 3: LLM arbitration."),
    3: ("Methods — \"Expert blinded review\"."),
    4: ("Results — headline-performance paragraph (Table S4a, paired tests), "
        "\"Residual errors: arbitration, not retrieval\" (Table S4b) and "
        "\"Domain breakdown (Table 3)\" (Tables S4c and S4d)."),
    5: ("Results — subsection heading \"Generator tier does not rescue baseline "
        "architectures (Supplementary S5)\"."),
    6: ("Results — \"Demonstration cases and patient-facing education (Figure 4)\"."),
    7: ("Results — \"Demonstration cases and patient-facing education (Figure 4)\"."),
    8: ("Results — \"Runtime cost\" (Figure 5A)."),
}
FILENAMES = {
    1: "S1_rule_base_16_rules.docx",
    2: "S2_arbitration_prompt_and_action_definitions.docx",
    3: "S3_expert_blinded_review.docx",
    4: "S4_benchmark_statistics_confusion_analysis.docx",
    5: "S5_generator_robustness_flagship_tier.docx",
    6: "S6_demonstration_case_reports.docx",
    7: "S7_patient_education_consultations.docx",
    8: "S8_runtime_per_demonstration_case.docx",
}


def main():
    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()

    # split on top-level "## S<n>." headings
    idx = [(i, int(m.group(1))) for i, l in enumerate(lines)
           if (m := re.match(r"^## S(\d+)\.\s*(.*)$", l))]
    assert [n for _, n in idx] == list(range(1, 9)), f"unexpected sections: {idx}"

    sections = {}
    for k, (start, n) in enumerate(idx):
        end = idx[k + 1][0] if k + 1 < len(idx) else len(lines)
        title = re.match(r"^## S\d+\.\s*(.*)$", lines[start]).group(1).strip()
        body = "\n".join(lines[start + 1:end]).strip("\n")
        sections[n] = (title, body)

    OUT.mkdir(parents=True, exist_ok=True)
    index_rows = []
    for n in range(1, 9):
        title, body = sections[n]
        md = (
            f"# Supplementary Material S{n}. {title}\n\n"
            f"**Where this is cited in the manuscript:** {LOCATIONS[n]}\n\n"
            f"**Part {n} of 8.** QianLieAnHui (probiopsy-rag), JAMIA submission "
            f"(Research and Applications).\n\n---\n\n"
            f"{body}\n"
        )
        out = OUT / FILENAMES[n]
        render_md(md, out, size=11, spacing=1.15,
                  heading_sizes=(14, 12, 11), cell_size=9.5)
        index_rows.append((n, FILENAMES[n], title, LOCATIONS[n]))

    # index document + markdown
    idx_md = [
        "# Supplementary material — file index and manuscript locations", "",
        "Eight standalone Word files, one per supplementary item of the JAMIA "
        "manuscript. Upload each file under the journal's supplementary-material "
        "slot, or use the combined `supplementary_material_S1-S7.docx` if a "
        "single file is requested.", "",
        "| File | Item | Cited in the manuscript |",
        "|---|---|---|",
    ]
    for n, fn, title, loc in index_rows:
        idx_md.append(f"| {fn} | S{n}. {title} | {loc} |")
    idx_text = "\n".join(idx_md)
    render_md(idx_text, OUT / "00_INDEX_对应位置.docx", size=11, spacing=1.15,
              heading_sizes=(14, 12, 11), cell_size=9.5)
    (OUT / "00_INDEX_对应位置.md").write_text(idx_text + "\n", encoding="utf-8")

    print(f"[split] {OUT}")
    for p in sorted(OUT.iterdir()):
        print(f"  {p.name} ({p.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
