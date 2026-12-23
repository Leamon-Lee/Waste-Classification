# -*- coding: utf-8 -*-
"""Generate the level-0 DFD for GreenEye."""
from pathlib import Path

W, H = 2800, 1300
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"
GREEN = "#70AD47"
DARK = "#1F3864"
LINE = "#344A72"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="{LINE}"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def text(x, y, value, size=40, weight=400, fill=DARK, anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{value}</text>')


def flow(x1, y1, x2, y2, label, lx, ly, anchor="middle"):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="6" marker-end="url(#arrow)"/>')
    text(lx, ly, label, 34, 500, "#263A5A", anchor)


text(80, 90, "GreenEye 顶层数据流图", 56, 800, DARK, "start")
text(2720, 90, "Level 0", 38, 500, "#6B7C93", "end")

# External entity: user
add(f'<rect x="110" y="470" width="430" height="300" rx="10" fill="{GREEN}"/>')
text(325, 590, "普通用户", 50, 700, "#FFFFFF")
text(325, 655, "Web端 / 微信小程序", 30, 400, "#F2FAEE")

# External entity: AI model
add(f'<rect x="2260" y="470" width="430" height="300" rx="10" fill="{GREEN}"/>')
text(2475, 590, "AI识别模型", 50, 700, "#FFFFFF")
text(2475, 655, "ConvNeXt-Base", 30, 400, "#F2FAEE")

# Process 0
add(f'<rect x="920" y="410" width="960" height="410" rx="70" fill="{BLUE}"/>')
add(f'<circle cx="980" cy="470" r="34" fill="#FFFFFF"/>')
text(980, 485, "0", 40, 800, BLUE)
text(1400, 590, "GreenEye", 60, 800, "#FFFFFF")
text(1400, 660, "垃圾分类识别系统", 44, 700, "#FFFFFF")
text(1400, 730, "识别 · 指南 · 统计", 34, 400, "#E8F0FF")

# Flows: user <-> system
flow(540, 540, 920, 540, "图片、语言、天数", 730, 510)
flow(920, 690, 540, 690, "识别结果、指南、统计", 730, 745)

# Flows: system <-> model
flow(1880, 540, 2260, 540, "待识别图像", 2070, 510)
flow(2260, 690, 1880, 690, "候选标签、置信度", 2070, 745)

# Legend
add(f'<rect x="120" y="1030" width="30" height="22" rx="4" fill="{GREEN}"/>')
text(170, 1052, "外部实体", 30, 400, "#44546A", "start")
add(f'<rect x="430" y="1030" width="30" height="22" rx="10" fill="{BLUE}"/>')
text(480, 1052, "加工", 30, 400, "#44546A", "start")
add(f'<line x1="700" y1="1041" x2="780" y2="1041" stroke="{LINE}" stroke-width="6" marker-end="url(#arrow)"/>')
text(800, 1052, "数据流", 30, 400, "#44546A", "start")
text(2720, 1250, "说明：AI识别模型为外部支撑角色，参与模型推理并返回候选结果。", 30, 400, "#6A7B90", "end")

add('</svg>')
out = Path(__file__).parent / "dfd_top.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
