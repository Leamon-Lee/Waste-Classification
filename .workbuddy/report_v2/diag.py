from docx import Document
from lxml import etree
import sys
doc = Document("Green Eye_课程设计报告（更新版）.docx")
# print how python-docx style resolution works for each paragraph
from docx.text.paragraph import Paragraph
for i, p in enumerate(doc.paragraphs[130:160], start=130):
    t = p.text.strip()
    st = p.style
    print(i, (st.name if st is not None else "None"), "|", t[:35])
