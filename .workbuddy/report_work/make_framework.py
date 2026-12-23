# -*- coding: utf-8 -*-
"""Generate the EcoVision functional framework diagram (SVG)."""
import html
from pathlib import Path

W, H = 5000, 2100
BLUE = "#4572C5"
WHITE = "#FFFFFF"
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"

# ── geometry ──
LEAF_W, LEAF_H = 160, 360
LEAF_GAP = 24
MODULE_GAP = 140
GROUP_GAP = 240
L2_W, L2_H = 380, 160
MODULE_W, MODULE_H = 260, 160
ROOT_W, ROOT_H = 1000, 230

ROOT_Y = 220
ROOT_BOTTOM = ROOT_Y + ROOT_H
L2_Y = 700
L2_BOTTOM = L2_Y + L2_H
MODULE_Y = 1090
MODULE_BOTTOM = MODULE_Y + MODULE_H
LEAF_Y = 1480
LEAF_BOTTOM = LEAF_Y + LEAF_H

ROOT_BUS_Y = 580
GROUP_BUS_Y = 970
LEAF_BUS_Y = 1360

# ── content ──
GROUPS = [
    {
        "label": "识别与指南",
        "modules": [
            {
                "label": "智能识别",
                "leaves": ["拍照识别", "图片上传", "自动检测", "AI识别", "结果展示"],
            },
            {
                "label": "处理指南",
                "leaves": ["分类知识", "投放提示", "物品提示", "指南检索"],
            },
        ],
    },
    {
        "label": "记录与统计",
        "modules": [
            {
                "label": "识别记录",
                "leaves": ["历史记录", "今日计数", "近365天"],
            },
            {
                "label": "数据统计",
                "leaves": [
                    "时间筛选", "汇总指标", "分类分布", "每日趋势", "物品排行", "分类统计"
                ],
            },
        ],
    },
    {
        "label": "系统管理",
        "modules": [
            {
                "label": "系统设置",
                "leaves": ["主题切换", "中英双语", "多端适配", "运行状态"],
            },
        ],
    },
]


def module_width(module):
    n = len(module["leaves"])
    return n * LEAF_W + (n - 1) * LEAF_GAP


def group_width(group):
    return sum(module_width(m) for m in group["modules"]) + \
        MODULE_GAP * (len(group["modules"]) - 1)


def esc(value):
    return html.escape(str(value), quote=True)


def vertical_chunks(label):
    # Keep Latin words together in the vertical stack.
    special = {
        "AI识别": ["AI", "识", "别"],
        "Top10排行": ["Top10", "排", "行"],
        "近365天": ["近365", "天"],
    }
    return special.get(label, list(label))


# ── layout ──
total_width = sum(group_width(g) for g in GROUPS) + GROUP_GAP * (len(GROUPS) - 1)
x = (W - total_width) / 2

# Store module/leaf positions
for group in GROUPS:
    group["x"] = x
    group["w"] = group_width(group)
    group["cx"] = x + group["w"] / 2
    mx = x
    for module in group["modules"]:
        module["x"] = mx
        module["w"] = module_width(module)
        module["cx"] = mx + module["w"] / 2
        module["leaves_pos"] = []
        lx = mx
        for leaf in module["leaves"]:
            module["leaves_pos"].append({"label": leaf, "x": lx, "cx": lx + LEAF_W / 2})
            lx += LEAF_W + LEAF_GAP
        mx += module["w"] + MODULE_GAP
    x += group["w"] + GROUP_GAP

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7"
          markerHeight="7" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="{BLUE}"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="{WHITE}"/>')


def line(x1, y1, x2, y2, arrow=False):
    marker = ' marker-end="url(#arrow)"' if arrow else ''
    add(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
        f'stroke="{BLUE}" stroke-width="5"{marker}/>')


def connect(parent_cx, parent_bottom, bus_y, child_centers, child_top):
    """Draw a classic org-chart connector with a horizontal bus."""
    add(f'<line x1="{parent_cx:g}" y1="{parent_bottom:g}" x2="{parent_cx:g}" '
        f'y2="{bus_y:g}" stroke="{BLUE}" stroke-width="5"/>')
    if len(child_centers) > 1:
        add(f'<line x1="{min(child_centers):g}" y1="{bus_y:g}" '
            f'x2="{max(child_centers):g}" y2="{bus_y:g}" '
            f'stroke="{BLUE}" stroke-width="5"/>')
    for cx in child_centers:
        if abs(cx - parent_cx) < 0.01:
            # Straight vertical from the parent to the child.
            add(f'<line x1="{cx:g}" y1="{max(parent_bottom, bus_y):g}" '
                f'x2="{cx:g}" y2="{child_top:g}" stroke="{BLUE}" stroke-width="5" '
                f'marker-end="url(#arrow)"/>')
        else:
            line(cx, bus_y, cx, child_top, arrow=True)


def box(x, y, w, h):
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{BLUE}"/>')


def htext(cx, cy, text, size, weight=400, tracking=0, opacity=1, baseline=None):
    if baseline is None:
        baseline = cy + size * 0.35
    add(f'<text x="{cx:g}" y="{baseline:g}" text-anchor="middle" '
        f'font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{WHITE}" opacity="{opacity}" letter-spacing="{tracking}">{esc(text)}</text>')


def vtext(cx, cy, label, size=48, line_height=56, weight=400):
    chunks = vertical_chunks(label)
    n = len(chunks)
    first = cy - (n - 1) * line_height / 2 + size * 0.35
    add(f'<text x="{cx:g}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="{size}" font-weight="{weight}" fill="{WHITE}">')
    for i, chunk in enumerate(chunks):
        add(f'<tspan x="{cx:g}" y="{first + i * line_height:g}">{esc(chunk)}</tspan>')
    add('</text>')


# ── connectors (behind boxes) ──
connect(W / 2, ROOT_BOTTOM, ROOT_BUS_Y, [g["cx"] for g in GROUPS], L2_Y)
for group in GROUPS:
    connect(group["cx"], L2_BOTTOM, GROUP_BUS_Y,
            [m["cx"] for m in group["modules"]], MODULE_Y)
for group in GROUPS:
    for module in group["modules"]:
        connect(module["cx"], MODULE_BOTTOM, LEAF_BUS_Y,
                [leaf["cx"] for leaf in module["leaves_pos"]], LEAF_Y)

# ── root ──
root_x = W / 2 - ROOT_W / 2
box(root_x, ROOT_Y, ROOT_W, ROOT_H)
htext(W / 2, 0, "GreenEye", 74, weight=700, tracking=1, baseline=324)
htext(W / 2, 0, "垃圾分类识别系统", 42, weight=400, tracking=3, opacity=0.95, baseline=390)

# ── level 2 groups ──
for group in GROUPS:
    box(group["cx"] - L2_W / 2, L2_Y, L2_W, L2_H)
    htext(group["cx"], L2_Y + L2_H / 2, group["label"], 56, weight=700)

# ── modules ──
for group in GROUPS:
    for module in group["modules"]:
        box(module["cx"] - MODULE_W / 2, MODULE_Y, MODULE_W, MODULE_H)
        htext(module["cx"], MODULE_Y + MODULE_H / 2, module["label"], 54, weight=600)

# ── leaves ──
for group in GROUPS:
    for module in group["modules"]:
        for leaf in module["leaves_pos"]:
            box(leaf["x"], LEAF_Y, LEAF_W, LEAF_H)
            vtext(leaf["cx"], LEAF_Y + LEAF_H / 2, leaf["label"])

add('</svg>')

out = Path(__file__).parent / "framework_v3.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
