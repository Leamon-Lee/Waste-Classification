# -*- coding: utf-8 -*-
"""Generate a code-backed level-1 DFD for GreenEye (figure 9-2)."""
from html import escape
from pathlib import Path

W, H = 3000, 1780
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
DARK = "#1F3864"
BLUE = "#4472C4"
GREEN = "#70AD47"
LINE = "#344A72"
STORE = "#EAF2FF"
MUTED = "#44546A"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add('''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="#344A72"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')


def esc(s):
    return escape(str(s), quote=False)


def text(x, y, s, size=30, weight=400, fill=DARK, anchor="middle", italic=False):
    extra = ' font-style="italic"' if italic else ""
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill="white", stroke=None, sw=3, rx=10, dash=None):
    sa = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{sa}{da}/>')


def line(x1, y1, x2, y2, arrow=True, color=LINE, sw=5):
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{marker}/>')


def flow_label(x, y, s, size=27, anchor="middle"):
    # White plate behind text so labels crossing a line stay readable.
    w = len(s) * size * 0.86 + 18
    if anchor == "middle":
        left = x - w / 2
    elif anchor == "end":
        left = x - w + 8
    else:
        left = x - 8
    add(f'<rect x="{left}" y="{y - size - 2}" width="{w}" height="{size + 12}" rx="7" fill="#fff" opacity="0.95"/>')
    text(x, y, s, size, 500, "#263A5A", anchor)


def external(x, y, w, h, title, sub):
    rect(x, y, w, h, fill=GREEN, rx=10)
    text(x + w / 2, y + h / 2 - 4, title, 46, 700, "#FFFFFF")
    text(x + w / 2, y + h / 2 + 52, sub, 29, 400, "#F2FAEE")


def process(x, y, w, h, pid, title, lines, size=30, line_gap=39):
    rect(x, y, w, h, fill=BLUE, rx=54)
    add(f'<circle cx="{x + 55}" cy="{y + 52}" r="30" fill="#FFFFFF" opacity="0.97"/>')
    text(x + 55, y + 63, pid, 29, 800, BLUE)
    ty = y + h * 0.36
    text(x + w / 2, ty, title, 45, 700, "#FFFFFF")
    for i, s in enumerate(lines):
        text(x + w / 2, ty + 60 + i * line_gap, s, size, 400, "#E8F0FF")


def store(x, y, w, h, title, sub):
    rect(x, y, w, h, fill=STORE, stroke=BLUE, sw=4, rx=6)
    rect(x, y, 16, h, fill=BLUE, rx=4)
    text(x + w / 2 + 8, y + h / 2 - 12, title, 44, 700, DARK)
    text(x + w / 2 + 8, y + h / 2 + 48, sub, 30, 400, MUTED)


# Title
text(80, 86, "GreenEye 一层数据流图", 56, 800, DARK, "start")
text(2920, 86, "Level 1", 38, 500, "#6B7C93", "end")

# External entities
external(80, 760, 370, 290, "普通用户", "Web端 / 微信小程序")
external(2300, 280, 590, 280, "AI识别模型", "ConvNeXt-Base · Top-5")

# Processes
process(700, 250, 800, 360, "P1", "图像识别与结果", [
    "图片校验 · 25MP 上限 · EXIF 转正",
    "Lock 串行推理 · Top-5 · 过滤 <0.5%",
    "recognized ≥50% · recordable ≥5%",
    "首选结果匹配指南 · 条件写记录",
], size=29, line_gap=35)
process(700, 710, 800, 330, "P2", "指南查询与本地化", [
    "指南目录 · 搜索 · 分类筛选",
    "名称 / 类别 / 投放建议的 en–zh 本地化",
])
process(700, 1270, 800, 340, "P3", "统计汇总与导出", [
    "DateRange 1–365 天（默认 7 天）",
    "total · unique_items · avg_confidence",
    "categories · daily · top_items（最多 20）",
    "export：明细最多 10,000 条",
], size=29, line_gap=38)

# Data stores
store(1750, 680, 700, 200, "D1 recognition_log", "SQLite · 服务端识别日志（WAL）")
store(1750, 1010, 700, 200, "D2 指南与翻译数据", "data/guides.json · data/translations.json")

# user <-> P1
line(450, 790, 700, 440)
flow_label(565, 602, "图片 / lang", 27)
line(700, 535, 450, 850)
flow_label(570, 690, "结果 / 指南", 27)

# user <-> P2
line(450, 850, 700, 850)
flow_label(575, 828, "搜索 / lang", 27)
line(700, 970, 450, 970)
flow_label(575, 946, "指南列表", 27)

# user <-> P3
line(445, 1050, 700, 1320)
flow_label(535, 1128, "days / lang", 27)
line(700, 1540, 150, 1050)
flow_label(405, 1265, "汇总 / 导出", 27)

# P1 <-> P2
line(900, 610, 900, 710)
flow_label(930, 668, "label / lang", 27, "start")
line(1250, 710, 1250, 610)
flow_label(1280, 668, "指南 / 译名 / 类别", 27, "start")

# P2 <-> P3
line(900, 1040, 900, 1270)
flow_label(930, 1122, "译名 / 类别 / 图标", 27, "start")
line(1250, 1270, 1250, 1040)
flow_label(1270, 1155, "label / category / lang", 23, "start")

# P1 <-> AI
line(1500, 360, 2300, 360)
flow_label(1900, 334, "待识别图像", 28)
line(2300, 480, 1500, 480)
flow_label(1900, 522, "Top-5 标签 / 分数", 28)

# P1 -> D1
line(1500, 555, 1850, 680)
flow_label(1910, 590, "识别记录（置信度 ≥5%）", 27)

# D1 -> P3 (routed round the right of D2 so it does not cross D2 -> P2)
add(f'<path d="M 2450 780 L 2525 780 L 2525 1340 L 1500 1340" fill="none" '
    f'stroke="{LINE}" stroke-width="5" stroke-linejoin="round" marker-end="url(#arrow)"/>')
flow_label(1930, 1316, "读取识别记录", 27)

# D2 -> P2
line(1750, 1085, 1500, 975)
flow_label(1615, 1035, "读取指南 / 翻译", 26)

# Legend
add(f'<rect x="80" y="1670" width="30" height="22" rx="4" fill="{GREEN}"/>')
text(120, 1692, "外部实体", 27, 400, MUTED, "start")
add(f'<rect x="350" y="1670" width="30" height="22" rx="10" fill="{BLUE}"/>')
text(390, 1692, "加工", 27, 400, MUTED, "start")
add(f'<rect x="560" y="1670" width="30" height="22" rx="3" fill="{STORE}" stroke="{BLUE}" stroke-width="3"/>')
text(600, 1692, "数据存储", 27, 400, MUTED, "start")
line(800, 1681, 880, 1681, sw=5)
text(892, 1692, "数据流", 27, 400, MUTED, "start")

# Footnote
text(80, 1730,
     "说明：D1 仅写入首选结果置信度 ≥5% 的识别记录；recognized ≥50%。本机历史由客户端维护（localStorage / wx storage），"
     "仅保留 ≥50% 的最近 50 条，不参与服务端统计。", 25, 400, "#5B6B7A", "start")
text(80, 1764,
     "D2 由 JsonGuideRepository 只读加载 data/guides.json 与 data/translations.json（265 类，en/zh）。",
     25, 400, "#5B6B7A", "start")

add('</svg>')
out = Path(__file__).parent / "dfd_level1_v5.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
