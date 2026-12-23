# -*- coding: utf-8 -*-
"""GreenEye 一层数据流图（Level 1）——正交走线、避开加工框。"""
from pathlib import Path
import html

W, H = 3000, 1780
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


def esc(s):
    return html.escape(str(s))


def text(x, y, value, size=34, weight=400, fill=DARK, anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(value)}</text>')
    return ""


def label(x, y, value, size=26, anchor="middle"):
    w = len(value) * size * 1.03
    add(f'<rect x="{x - w / 2 - 8}" y="{y - size - 2}" width="{w + 16}" height="{size * 1.55}" rx="8" fill="#FFFFFF" opacity="0.95"/>')
    text(x, y, value, size, 500, "#263A5A", anchor)


def path(points, lab=None, lx=None, ly=None, size=26, head=True):
    pts = " ".join(f"{x},{y}" for x, y in points)
    mk = ' marker-end="url(#arrow)"' if head else ''
    add(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"{mk}/>')
    if lab:
        label(lx, ly, lab, size)


def green_box(x, y, w, h, title, sub):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{GREEN}"/>')
    text(x + w / 2, y + h / 2 - 12, title, 44, 700, "#FFFFFF")
    text(x + w / 2, y + h / 2 + 48, sub, 26, 400, "#F2FAEE")


def process(x, y, w, h, num, title, sub, lines):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="46" fill="{BLUE}"/>')
    add(f'<circle cx="{x + 58}" cy="{y + 48}" r="28" fill="#FFFFFF" opacity="0.95"/>')
    text(x + 58, y + 61, num, 29, 800, BLUE)
    text(x + w / 2, y + 100, title, 40, 700, "#FFFFFF")
    for i, line in enumerate(lines):
        text(x + w / 2, y + 150 + i * 40, line, 27, 400, "#E8F0FF")


def store(x, y, w, h, title, sub):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{STORE}" stroke="{BLUE}" stroke-width="4"/>')
    text(x + 28, y + 54, "D", 28, 800, BLUE, "start")
    text(x + w / 2 + 18, y + 56, title, 30, 700, DARK)
    text(x + w / 2, y + 108, sub, 24, 400, "#44546A")


text(80, 96, "GreenEye 一层数据流图", 56, 800, DARK, "start")
text(2920, 96, "Level 1", 38, 500, "#6B7C93", "end")

# ── 外部实体 ──
green_box(70, 480, 380, 220, "普通用户", "Web 端 / 微信小程序")
green_box(2610, 430, 350, 200, "AI 识别模型", "ConvNeXt-Base")
green_box(2610, 1000, 350, 180, "管理员", "统计导出（可选）")

# ── 数据存储 ──
store(1420, 1330, 520, 140, "识别记录", "recognition_log（SQLite）")
store(1980, 1330, 640, 140, "指南与翻译", "guides.json / translations.json")

# ── 加工 ──
process(650, 380, 500, 320, "P1", "图像识别", "", ["校验与解码图片", "调用模型推理 · Top-5", "匹配指南 · 返回结果"])
process(650, 820, 500, 280, "P2", "指南查询", "", ["关键词搜索", "类别筛选", "名称与类别本地化"])
process(1250, 820, 500, 280, "P3", "统计汇总", "", ["按 1–365 天汇总", "分类占比 · 每日趋势", "热门物品 · 导出"])

# ── 数据流 ──
# 用户 → P1
path([(450, 540), (650, 540)], "图片、语言", 550, 518)
path([(650, 640), (450, 640)], "识别结果", 550, 672)
# 用户 → P1（页面/上传，绕上方）
path([(240, 480), (240, 380), (650, 380)], "页面、上传", 450, 360)
# P1 → 用户：指南（绕下方）
path([(910, 700), (910, 760), (330, 760), (330, 700)], "指南、处理建议", 620, 786)

# P1 ↔ 模型
path([(1150, 500), (2610, 500)], "待识别图像", 1880, 478)
path([(2610, 570), (1150, 570)], "候选标签、置信度", 1880, 602)

# P1 → D1 写入（P1 右侧向下，经过 P3 右侧通道）
path([(1150, 610), (1200, 610), (1200, 750), (1850, 750), (1850, 1330)], "写入记录（置信度 ≥5%）", 1520, 728, 23)

# D2 → P1 读取指南（从 D2 顶部上行，到 P3 上方后左转进入 P1 右侧）
path([(2200, 1330), (2200, 370), (1150, 370)], "读取指南", 1700, 348, 23)

# 用户 → P2（P2 左缘 x=650）
path([(450, 890), (650, 890)], "搜索词、类别", 550, 868)
path([(650, 1060), (450, 1060)], "指南列表", 550, 1092)
# P2 读 D2（从 P2 底部下行，到 D2 左侧）
path([(900, 1100), (900, 1290), (1980, 1290), (1980, 1330)], "读取指南与翻译", 1400, 1268, 23)
# P2 读 D2（经 P2 底部到 D2 左侧）


# 用户 → P3（P3 左缘 x=1250）
path([(1250, 1010), (450, 1010)], "统计汇总", 800, 1042)
# D1 → P3
path([(1600, 1330), (1600, 1100)], "识别记录", 1600, 1250, 23)
# 管理员 → P3 导出
path([(2610, 1060), (1500, 1060), (1500, 1100)], "导出明细（≤10000 条）", 2100, 1038, 23)

# 图例
add(f'<rect x="120" y="1490" width="34" height="26" rx="4" fill="{GREEN}"/>')
text(170, 1514, "外部实体", 27, 400, "#44546A", "start")
add(f'<rect x="380" y="1490" width="34" height="26" rx="12" fill="{BLUE}"/>')
text(430, 1514, "加工", 27, 400, "#44546A", "start")
add(f'<rect x="600" y="1490" width="60" height="26" rx="4" fill="{STORE}" stroke="{BLUE}" stroke-width="3"/>')
text(680, 1514, "数据存储", 27, 400, "#44546A", "start")
add(f'<line x1="940" y1="1503" x2="1030" y2="1503" stroke="{LINE}" stroke-width="5" marker-end="url(#arrow)"/>')
text(1050, 1514, "数据流", 27, 400, "#44546A", "start")
text(2880, 1700, "说明：写入阈值为置信度 ≥5%；本机历史在客户端保存（置信度 ≥50%，最多 50 条），不参与服务端统计。", 27, 400, "#6A7B90", "end")

add("</svg>")
out = Path(__file__).with_name("dfd_level1_v4.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
