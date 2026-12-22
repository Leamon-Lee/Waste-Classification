# -*- coding: utf-8 -*-
"""GreenEye 数据库 E-R 图。"""
from pathlib import Path
import html

W, H = 2300, 1060
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"
BLUE_D = "#2F5597"
GREEN = "#70AD47"
GREEN_L = "#EAF3E1"
GREY = "#7F8C8D"
INK = "#1F3864"
SUB = "#44546A"
LINE = "#8C9BAE"
ORANGE = "#ED7D31"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def esc(s):
    return html.escape(str(s))


def text(x, y, v, size=30, weight=400, fill=INK, anchor="start"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(v)}</text>')
    return ""


def entity(x, y, w, h, title, rows, fill=BLUE, header_h=74):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" stroke="{fill}" stroke-width="4"/>')
    add(f'<path d="M {x+14} {y} H {x+w-14} Q {x+w} {y} {x+w} {y+14} V {y+header_h} H {x} V {y+14} Q {x} {y} {x+14} {y} Z" fill="{fill}"/>')
    text(x + w / 2, y + header_h / 2 + 12, title, 32, 700, "#FFFFFF", "middle")
    y0 = y + header_h + 46
    for i, (k, v, pk) in enumerate(rows):
        row_y = y0 + i * 48
        if pk:
            add(f'<circle cx="{x+36}" cy="{row_y-9}" r="9" fill="{ORANGE}"/>')
        text(x + 60, row_y, k, 26, 700 if pk else 500, INK)
        text(x + 60 + 290, row_y, v, 24, 400, SUB)
        if i < len(rows) - 1:
            add(f'<line x1="{x+20}" y1="{row_y+19}" x2="{x+w-20}" y2="{row_y+19}" stroke="#E3E9F2" stroke-width="2"/>')


def note(x, y, w, h, title, lines, fill=GREEN_L, stroke=GREEN, tcolor=INK, tcolor2="#4F7D2E"):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-dasharray="14 10"/>')
    text(x + 28, y + 56, title, 29, 700, tcolor2)
    for i, line in enumerate(lines):
        text(x + 28, y + 100 + i * 38, line, 23, 400, tcolor)


add(text(110, 96, "GreenEye 数据库 E-R 图", 56, 800, INK))
add(text(W - 110, 96, "SQLite · recognition_log（核心实体）", 30, 500, GREY, "end"))

entity(800, 160, 700, 500, "识别记录 recognition_log", [
    ("id", "INTEGER  主键，自增", True),
    ("label", "TEXT  模型原始标签", False),
    ("display_name", "TEXT  中文物品名", False),
    ("category", "TEXT  垃圾类别（四大类）", False),
    ("confidence", "REAL  置信度 0.00–1.00", False),
    ("inference_ms", "REAL  推理耗时（毫秒）", False),
    ("created_at", "TEXT  创建时间（本地时间）", False),
])

note(90, 230, 520, 330, "指南与翻译数据（JSON）", [
    "data/guides.json：265 条物品指南",
    "  display_name / category / tips",
    "  icon / color",
    "data/translations.json：英文名称与提示",
    "通过 label 与模型标签、指南条目关联，",
    "不建立额外的关系表。",
])
note(1690, 230, 530, 330, "本机历史（客户端）", [
    "Web：localStorage，最多 50 条",
    "小程序：wx.storage，最多 50 条",
    "仅保存置信度 ≥50% 的结果",
    "不保存原图，不参与服务端统计",
    "两端本地历史互不共享。",
])
note(90, 640, 520, 330, "模型与标签（说明）", [
    "模型：ConvNeXt-Base（265 类垃圾）",
    "图片 → 模型 → 候选标签（Top-5）",
    "→ 置信度过滤（≥0.5%）→ 选首选标签",
    "→ 查指南（guides.json）→ 返回结果",
    "→ 置信度 ≥5% 时写入 recognition_log",
], fill="#F3F6FB", stroke=BLUE, tcolor=INK, tcolor2=BLUE_D)
note(800, 720, 700, 250, "索引与约束", [
    "PRIMARY KEY (id)：自增主键",
    "idx_log_created (created_at)：按时间范围统计",
    "统计口径：总数 / 不同物品 / 平均置信度 /",
    "分类分布 / 每日趋势 / Top20 物品",
], fill="#E8EEF7", stroke=BLUE, tcolor=INK, tcolor2=BLUE_D)

# 连接线
add(f'<line x1="610" y1="385" x2="800" y2="385" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8"/>')
text(625, 365, "按 label 查询", 22, 500, SUB)
add(f'<line x1="1500" y1="385" x2="1690" y2="385" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8"/>')
text(1515, 365, "写入本地", 22, 500, SUB)
add(f'<line x1="1150" y1="660" x2="1150" y2="720" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8"/>')
text(1170, 700, "依赖 created_at 索引", 22, 500, SUB)

add("</svg>")
out = Path(__file__).with_name("er_v4.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
