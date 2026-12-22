# -*- coding: utf-8 -*-
"""Replace only the two requested diagrams in the latest report."""
from pathlib import Path
from docx import Document
from docx.shared import Cm

HERE = Path(__file__).parent
SRC = HERE / "report_latest.docx"
OUT = HERE / "report_updated.docx"

doc = Document(SRC)
paras = doc.paragraphs

targets = [
    (174, "图 8-1", HERE / "component_v5.png"),
    (192, "图 9-2", HERE / "dfd_level1_v5.png"),
]
for idx, caption_prefix, image_path in targets:
    p = paras[idx]
    assert p._p.xpath(".//w:drawing"), (idx, "expected a picture paragraph")
    nxt = paras[idx + 1].text.strip()
    assert nxt.startswith(caption_prefix), (idx, nxt)
    p.clear()
    p.alignment = 1  # center, same as the old figure paragraphs
    p.add_run().add_picture(str(image_path), width=Cm(14.82))

doc.save(OUT)
print("saved", OUT)

# Verification
check = Document(OUT)
print("paragraphs", len(check.paragraphs), "tables", len(check.tables), "shapes", len(check.inline_shapes))
for i in (8, 10):
    sh = check.inline_shapes[i]
    print("shape", i, round(sh.width.cm, 2), round(sh.height.cm, 2))
print("captions:", check.paragraphs[175].text.strip(), "|", check.paragraphs[193].text.strip())
