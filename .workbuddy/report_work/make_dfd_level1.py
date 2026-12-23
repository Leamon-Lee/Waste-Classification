# -*- coding: utf-8 -*-
"""Generate the level-1 DFD for GreenEye."""
from pathlib import Path
from math import hypot

W, H = 3000, 1760
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"
GREEN = "#70AD47"
DARK = "#1F3864"
LINE = "#344A72"
STORE = "#EAF2FF"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="{LINE}"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def text(x, y, value, size=38, weight=400, fill=DARK, anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{value}</text>')


def arrow(x1, y1, x2, y2, label, lx, ly, size=31, anchor="middle", bg=True):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="5" marker-end="url(#arrow)"/>')
    if bg:
        # Estimate a small white plate behind the label so crossing lines stay readable.
        w = len(label) * size * 0.93
        h = size * 1.45
        add(f'<rect x="{lx - w / 2 - 8}" y="{ly - size - 4}" width="{w + 16}" height="{h}" rx="8" fill="#FFFFFF" opacity="0.92"/>')
    text(lx, ly, label, size, 500, "#263A5A", anchor)


def green_box(x, y, w, h, title, sub):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{GREEN}"/>')
    text(x + w / 2, y + h / 2 - 12, title, 46, 700, "#FFFFFF")
    text(x + w / 2, y + h / 2 + 52, sub, 28, 400, "#F2FAEE")


def process(x, y, w, h, title, sub, lines=()):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="48" fill="{BLUE}"/>')
    add(f'<circle cx="{x + 54}" cy="{y + 46}" r="28" fill="#FFFFFF" opacity="0.95"/>')
    text(x + 54, y + 59, title.split()[0], 30, 800, BLUE)
    if lines:
        text(x + w / 2, y + h / 2 - 15, title, 43, 700, "#FFFFFF")
        for i, line in enumerate(lines):
            text(x + w / 2, y + h / 2 + 45 + i * 42, line, 30, 400, "#E8F0FF")
    else:
        text(x + w / 2, y + h / 2 - 2, title, 43, 700, "#FFFFFF")
        text(x + w / 2, y + h / 2 + 60, sub, 30, 400, "#E8F0FF")


def store(x, y, w, h, title, sub):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{STORE}" stroke="{BLUE}" stroke-width="4"/>')
    add(f'<rect x="{x}" y="{y}" width="16" height="{h}" rx="4" fill="{BLUE}"/>')
    text(x + w / 2 + 8, y + h / 2 - 8, title, 42, 700, "#1F3864")
    text(x + w / 2 + 8, y + h / 2 + 50, sub, 29, 400, "#44546A")


text(80, 88, "GreenEye 一层数据流图", 56, 800, DARK, "start")
text(2920, 88, "Level 1", 38, 500, "#6B7C93", "end")

# External entities
green_box(70, 738, 380, 282, "普通用户", "Web端 / 微信小程序")
green_box(2420, 250, 460, 300, "AI识别模型", "ConvNeXt-Base")

# Processes
process(780, 280, 760, 360, "P1 图像识别与结果",
        "", ["图片校验 · 模型推理 · 指南匹配", "条件写日志 · 返回识别结果"])
process(1820, 720, 700, 300, "P2 指南查询与本地化",
        "", ["指南目录 · 名称/类别翻译"])
process(780, 1280, 760, 300, "P3 统计汇总与导出",
        "", ["范围汇总 · 分类/趋势/排行 · 导出"])

# Data stores
store(780, 840, 760, 250, "D1 recognition_log", "SQLite · 服务端识别日志")
store(1820, 1310, 700, 250, "D2 指南与翻译数据", "guides.json · translations.json")

# User <-> P1
arrow(450, 800, 780, 430, "图片、语言", 580, 630)
arrow(780, 570, 450, 900, "结果、指南", 600, 790)

# P1 <-> AI model
arrow(1540, 330, 2420, 330, "待识别图像", 1980, 300)
arrow(2420, 450, 1540, 450, "候选标签、置信度", 1980, 505)

# P1 <-> P2
arrow(1540, 600, 1820, 760, "标签、语言", 1740, 650, 30)
arrow(1820, 920, 1540, 520, "指南、译名", 1680, 830, 30)

# P1 -> D1 and D1 -> P3
arrow(1160, 640, 1160, 840, "识别记录（≥5%）", 1370, 750)
arrow(1160, 1090, 1160, 1280, "读取记录", 1320, 1195)

# User <-> P3
arrow(400, 1020, 780, 1360, "天数、语言", 560, 1180)
arrow(780, 1520, 120, 1020, "汇总、导出", 500, 1260)

# P2 -> D2
arrow(2170, 1020, 2170, 1310, "读取指南/翻译", 2400, 1180)

# P3 <-> D2
arrow(1540, 1360, 1820, 1360, "分类键", 1680, 1335, 30)
arrow(1820, 1480, 1540, 1480, "译名、类别", 1680, 1535, 30)

# Legend
add(f'<rect x="120" y="1660" width="30" height="22" rx="4" fill="{GREEN}"/>')
text(170, 1682, "外部实体", 28, 400, "#44546A", "start")
add(f'<rect x="430" y="1660" width="30" height="22" rx="10" fill="{BLUE}"/>')
text(480, 1682, "加工", 28, 400, "#44546A", "start")
add(f'<rect x="700" y="1660" width="30" height="22" rx="3" fill="{STORE}" stroke="{BLUE}" stroke-width="3"/>')
text(750, 1682, "数据存储", 28, 400, "#44546A", "start")
add(f'<line x1="970" y1="1671" x2="1050" y2="1671" stroke="{LINE}" stroke-width="5" marker-end="url(#arrow)"/>')
text(1070, 1682, "数据流", 28, 400, "#44546A", "start")
text(2900, 1682, "说明：普通用户与 AI 模型为外部实体；服务端记录阈值为置信度 ≥ 5%。", 27, 400, "#6A7B90", "end")

add('</svg>')
out = Path(__file__).parent / "dfd_level1.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
