# -*- coding: utf-8 -*-
"""GreenEye 顶层数据流图（Level 0）。"""
from pathlib import Path
import html

W, H = 2800, 1250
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


def esc(s):
    return html.escape(str(s))


def text(x, y, value, size=40, weight=400, fill=DARK, anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(value)}</text>')
    return ""


def flow(x1, y1, x2, y2, label, lx, ly, anchor="middle"):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="6" marker-end="url(#arrow)"/>')
    text(lx, ly, label, 32, 500, "#263A5A", anchor)


text(80, 90, "GreenEye 顶层数据流图", 56, 800, DARK, "start")
text(2720, 90, "Level 0", 38, 500, "#6B7C93", "end")

# 外部实体：用户
add(f'<rect x="110" y="450" width="440" height="300" rx="10" fill="{GREEN}"/>')
text(330, 570, "普通用户", 50, 700, "#FFFFFF")
text(330, 640, "Web 端 / 微信小程序", 28, 400, "#F2FAEE")

# 外部实体：AI 模型
add(f'<rect x="2250" y="450" width="440" height="300" rx="10" fill="{GREEN}"/>')
text(2470, 570, "AI 识别模型", 50, 700, "#FFFFFF")
text(2470, 640, "ConvNeXt-Base", 28, 400, "#F2FAEE")

# 加工 0
add(f'<rect x="920" y="400" width="960" height="400" rx="70" fill="{BLUE}"/>')
add(f'<circle cx="985" cy="465" r="34" fill="#FFFFFF"/>')
text(985, 480, "0", 40, 800, BLUE)
text(1400, 580, "GreenEye", 60, 800, "#FFFFFF")
text(1400, 650, "垃圾分类识别系统", 42, 700, "#FFFFFF")
text(1400, 720, "识别 · 指南 · 统计", 32, 400, "#E8F0FF")

# 数据流
flow(550, 520, 920, 520, "图片、语言、天数", 735, 492)
flow(920, 690, 550, 690, "识别结果、指南、统计", 735, 742)
flow(1880, 520, 2250, 520, "待识别图像", 2065, 492)
flow(2250, 690, 1880, 690, "候选标签、置信度", 2065, 742)

# 图例
add(f'<rect x="130" y="990" width="34" height="26" rx="4" fill="{GREEN}"/>')
text(180, 1014, "外部实体", 30, 400, "#44546A", "start")
add(f'<rect x="440" y="990" width="34" height="26" rx="12" fill="{BLUE}"/>')
text(490, 1014, "加工", 30, 400, "#44546A", "start")
add(f'<line x1="700" y1="1004" x2="790" y2="1004" stroke="{LINE}" stroke-width="6" marker-end="url(#arrow)"/>')
text(812, 1014, "数据流", 30, 400, "#44546A", "start")
text(2720, 1180, "说明：AI 识别模型作为外部支撑角色，参与模型推理并返回候选结果。", 30, 400, "#6A7B90", "end")

add("</svg>")
out = Path(__file__).with_name("dfd_top_v4.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
