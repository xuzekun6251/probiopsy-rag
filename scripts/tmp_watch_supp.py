# -*- coding: utf-8 -*-
"""Copy the staged combined supplementary into the package once Word releases it."""
import shutil
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
PKG = Path("outputs/submission/JAMIA投稿文件")
SRC = Path("outputs/submission/jamia/supplementary_material_S1-S7.docx")
DST = PKG / "supplementary_material_S1-S7.docx"

for i in range(360):
    try:
        with open(DST, "r+b"):
            pass
        shutil.copy2(SRC, DST)
        print(f"[watch] supplementary replaced at {time.strftime('%H:%M:%S')}")
        raise SystemExit(0)
    except SystemExit:
        raise
    except OSError:
        if i % 20 == 0:
            print(f"[watch] locked (poll {i + 1})", flush=True)
        time.sleep(30)
print("[watch] gave up after ~3 h")
raise SystemExit(2)
