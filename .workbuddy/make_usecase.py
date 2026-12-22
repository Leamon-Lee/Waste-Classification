# -*- coding: utf-8 -*-
"""Generate the Green Eye use case diagram (SVG)."""
from math import hypot
from pathlib import Path
import html

W, H = 2800, 3300
BLUE = "#4472C4"
GREEN = "#70AD47"
LINE = "#8C9BAE"
DASH = "#7F8C8D"
TEXT_DARK = "#596579"
TITLE = "#2F5597"
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"

# System boundary
BX, BY, BW, BH = 280, 220, 2240, 2880

# Use case geometry
BASE_X, MID_X, THIRD_X = 800, 1550, 2200
RX, RY = 230, 65
THIRD_RX = 210

# Use cases: (key, label, x, y, rx)
base = [
    ("B1", "拍照识别", BASE_X, 700, RX),
    ("B2", "上传图片识别", BASE_X, 1000, RX),
    ("B3", "自动检测识别", BASE_X, 1300, RX),
    ("B4", "查看处理指南", BASE_X, 1600, RX),
    ("B5", "查看识别记录", BASE_X, 1900, RX),
    ("B6", "查看数据统计", BASE_X, 2200, RX),
    ("B7", "切换主题", BASE_X, 2500, RX),
    ("B8", "切换语言", BASE_X, 2800, RX),
]

included = [
    ("I3", "AI图像识别", MID_X, 1000, RX),
    ("I4", "显示识别结果", MID_X, 1300, RX),
    ("I5", "查询处理指南", MID_X, 1600, RX),
    ("I7", "读取历史记录", MID_X, 1900, RX),
    ("I8", "查询统计数据", MID_X, 2200, RX),
    ("I9", "保存识别记录", THIRD_X, 700, THIRD_RX),
    ("I6", "模型推理", THIRD_X, 1000, THIRD_RX),
]

uc = {key: {"label": label, "x": x, "y": y, "rx": rx,
            "ry": RY} for key, label, x, y, rx in base + included}


def esc(s):
    return html.escape(str(s), quote=True)


def boundary_point(key, target):
    """Point on a use case ellipse in the direction of target (x, y)."""
    u = uc[key]
    dx = target[0] - u["x"]
    dy = target[1] - u["y"]
    t = 1.0 / hypot(dx / u["rx"], dy / u["ry"])
    return (u["x"] + dx * t, u["y"] + dy * t)


def label(cx, baseline, text, size=26, weight=500, color=TEXT_DARK,
          italic=False, anchor="middle"):
    style = ' font-style="italic"' if italic else ""
    return (f'<text x="{cx:g}" y="{baseline:g}" text-anchor="{anchor}" '
            f'font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}"{style}>{esc(text)}</text>')


svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="open-arrow" viewBox="0 0 10 10" refX="10" refY="5"
          markerWidth="7" markerHeight="7" orient="auto"
          markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10" fill="none" stroke="{DASH}" stroke-width="1.6"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

# System boundary and title
add(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" fill="none" '
    f'stroke="#A6A6A6" stroke-width="3"/>')
add(f'<text x="{BX + 40}" y="{BY + 90}" font-family="{FONT}" '
    f'font-size="44" font-weight="700" fill="{TITLE}">'
    f'{esc("Green Eye 垃圾分类识别系统")}</text>')


def actor(cx, cy, name):
    add(f'<g fill="none" stroke="{GREEN}" stroke-width="16" '
        f'stroke-linecap="round" stroke-linejoin="round">')
    add(f'<circle cx="{cx:g}" cy="{cy - 88:g}" r="26" fill="{GREEN}" stroke="none"/>')
    add(f'<line x1="{cx:g}" y1="{cy - 58:g}" x2="{cx:g}" y2="{cy + 28:g}"/>')
    add(f'<line x1="{cx - 50:g}" y1="{cy - 30:g}" x2="{cx + 50:g}" y2="{cy - 30:g}"/>')
    add(f'<line x1="{cx:g}" y1="{cy + 28:g}" x2="{cx - 38:g}" y2="{cy + 100:g}"/>')
    add(f'<line x1="{cx:g}" y1="{cy + 28:g}" x2="{cx + 38:g}" y2="{cy + 100:g}"/>')
    add('</g>')
    add(label(cx, cy + 150, name, size=32, weight=600, color=GREEN))


# Actor positions
LEFT_ACTOR = (145, 1750)
RIGHT_ACTOR = (2655, 1000)

# Association lines from actors to use cases (drawn under the actors).
# Gentle curved fan keeps every association clear of the other use cases.
ax, ay = LEFT_ACTOR
for key, _, _, _, _ in base:
    u = uc[key]
    end_x = u["x"] - u["rx"]
    end_y = u["y"]
    add(f'<path d="M {ax:g} {ay:g} C {ax + 90:g} {ay:g} '
        f'{end_x - 90:g} {end_y:g} {end_x:g} {end_y:g}" '
        f'fill="none" stroke="{LINE}" stroke-width="3"/>')

pt = boundary_point("I6", RIGHT_ACTOR)
add(f'<line x1="{RIGHT_ACTOR[0]:g}" y1="{RIGHT_ACTOR[1]:g}" '
    f'x2="{pt[0]:g}" y2="{pt[1]:g}" stroke="{LINE}" stroke-width="3"/>')


def include(src, dst, label_pos, condition=None, condition_pos=None,
            text="«include»"):
    p1 = boundary_point(src, (uc[dst]["x"], uc[dst]["y"]))
    p2 = boundary_point(dst, (uc[src]["x"], uc[src]["y"]))
    add(f'<line x1="{p1[0]:g}" y1="{p1[1]:g}" x2="{p2[0]:g}" y2="{p2[1]:g}" '
        f'stroke="{DASH}" stroke-width="3" stroke-dasharray="14 10" '
        f'marker-end="url(#open-arrow)"/>')
    add(label(label_pos[0], label_pos[1], text, size=26, weight=500, color=TEXT_DARK))
    if condition:
        add(label(condition_pos[0], condition_pos[1], condition,
                  size=24, weight=500, color=TEXT_DARK))


# Include / extend relationships
include("B1", "I3", (1150, 810))
include("B2", "I3", (1175, 975))
include("B3", "I3", (1150, 1130))
include("I3", "I4", (1615, 1160))
include("I4", "I5", (1615, 1460))
include("B4", "I5", (1175, 1575))
include("B5", "I7", (1175, 1875))
include("B6", "I8", (1175, 2175))
include("I3", "I6", (1885, 975))
include("I9", "I3", (1885, 800), condition="[置信度≥50%]",
        condition_pos=(1885, 828), text="«extend»")

# Use cases
for key, label_text, x, y, rx in base + included:
    add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{RY}" fill="{BLUE}"/>')
    add(f'<text x="{x}" y="{y + 13}" text-anchor="middle" '
        f'font-family="{FONT}" font-size="36" font-weight="500" '
        f'fill="#FFFFFF">{esc(label_text)}</text>')

# Actors (on top of association lines)
actor(*LEFT_ACTOR, "普通用户")
actor(*RIGHT_ACTOR, "AI识别模型")

add('</svg>')

out = Path(__file__).parent / "GreenEye用例图.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
