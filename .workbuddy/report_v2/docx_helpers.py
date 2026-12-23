# -*- coding: utf-8 -*-
"""共享的 docx 写入辅助：克隆模板段落以保持一致的中文排版。"""
from copy import deepcopy

from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph


class Builder:
    def __init__(self, doc):
        paras = doc.paragraphs
        self.doc = doc
        # 模板段落：正文 P64、二级标题 P75（加粗 14pt）、图题 P74、一级标题 P110、Subtitle P71
        # 用最后几个真正的一级标题段落做模板（避免误用其他样式）
        h_real = next(p for p in paras if p.style is not None and p.style.name == "Heading 3"
                      and p.text.strip() == "项目版本及里程碑计划")
        self.tmpl_heading_real = deepcopy(h_real._p)
        self.tmpl_body = deepcopy(paras[65]._p)
        self.tmpl_sub = deepcopy(paras[95]._p)
        self.tmpl_caption = deepcopy(paras[74]._p)
        self.tmpl_heading = deepcopy(paras[110]._p)
        self.tmpl_subtitle = deepcopy(paras[71]._p)

    # ── 基础克隆 ──
    @staticmethod
    def set_para_text(p, text):
        rpr = None
        for r in p.runs:
            if r._r.rPr is not None:
                rpr = deepcopy(r._r.rPr)
                break
        for child in list(p._p):
            if child.tag != qn("w:pPr"):
                p._p.remove(child)
        r = p.add_run(text)
        if rpr is not None:
            r._r.insert(0, deepcopy(rpr))
        return p

    def clone(self, template_el, text, keep_with_next=None):
        el = deepcopy(template_el)
        p = Paragraph(el, self.doc._body)
        self.set_para_text(p, text)
        if keep_with_next is not None:
            p.paragraph_format.keep_with_next = keep_with_next
        return p

    def _final_sectpr(self):
        return self.doc.element.body.find(qn("w:sectPr"))

    def append(self, p):
        self._final_sectpr().addprevious(p._p)
        return p

    # ── 追加到文末 ──
    def body(self, text):
        return self.append(self.clone(self.tmpl_body, text))

    def sub(self, text):
        # 二级标题模板：来自原报告“3.2.1 识别与指南”段落（Normal + 加粗 14pt + keepNext）
        return self.append(self.clone(self.tmpl_sub, text, keep_with_next=True))

    def heading(self, text):
        # 一级标题：克隆模板中“项目版本及里程碑计划”的段落（含编号 numId=4），再追加到文末
        return self.append(self.clone(self.tmpl_heading_real, text, keep_with_next=True))

    def subtitle(self, text):
        return self.append(self.clone(self.tmpl_subtitle, text, keep_with_next=True))

    def caption(self, text, for_table=False):
        p = self.clone(self.tmpl_caption, text)
        p.paragraph_format.keep_with_next = bool(for_table)
        return self.append(p)

    def picture(self, path, width_cm):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(4)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        return p

    # ── 表格 ──
    @staticmethod
    def set_run_font(run, size=10.5, bold=False, font_name="宋体"):
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        rpr = run._r.get_or_add_rPr()
        rfonts = rpr.rFonts
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(qn("w:eastAsia"), font_name)
        rfonts.set(qn("w:ascii"), font_name)
        rfonts.set(qn("w:hAnsi"), font_name)

    def fill_cell(self, cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5):
        for extra in list(cell.paragraphs[1:]):
            extra._p.getparent().remove(extra._p)
        p = cell.paragraphs[0]
        for child in list(p._p):
            if child.tag != qn("w:pPr"):
                p._p.remove(child)
        lines = str(text).split("\n")
        for i, line in enumerate(lines):
            run = p.add_run(line)
            self.set_run_font(run, size, bold)
            if i < len(lines) - 1:
                run.add_break()
        p.alignment = align
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    @staticmethod
    def set_table_borders(table):
        tblPr = table._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "4")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
            borders.append(el)
        tblPr.insert_element_before(
            borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
            "w:tblCaption", "w:tblDescription"
        )

    def table(self, data, widths, header=True, font_size=10.5, left_cols=(), center_cols=None):
        table = self.doc.add_table(rows=len(data), cols=len(widths))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        self.set_table_borders(table)
        tblPr = table._tbl.tblPr
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is not None:
            tblW.set(qn("w:type"), "dxa")
            tblW.set(qn("w:w"), str(int(sum(widths) * 567)))
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.insert_element_before(
            layout, "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"
        )
        for ci, width in enumerate(widths):
            table.columns[ci].width = Cm(width)
        for ri, row in enumerate(data):
            trPr = table.rows[ri]._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if header and ri == 0:
                trPr.append(OxmlElement("w:tblHeader"))
            for ci, value in enumerate(row):
                cell = table.cell(ri, ci)
                cell.width = Cm(widths[ci])
                if header and ri == 0:
                    align = WD_ALIGN_PARAGRAPH.CENTER
                elif ci in left_cols:
                    align = WD_ALIGN_PARAGRAPH.LEFT
                else:
                    align = WD_ALIGN_PARAGRAPH.CENTER
                self.fill_cell(cell, value, bold=(header and ri == 0), align=align, size=font_size)
        return table

    def append_table(self, table):
        self._final_sectpr().addprevious(table._tbl)
        return table
