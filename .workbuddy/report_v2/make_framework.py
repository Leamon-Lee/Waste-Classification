# -*- coding: utf-8 -*-
"""GreenEye 系统功能结构图（参照 EcoVision 功能框架图的层级树样式）。"""
from pathlib import Path
import html

W, H = 4200, 1900
BLUE = "#4572C5"
WHITE = "#FFFFFF"
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"

# ── 树结构：GreenEye → 三个一级模块 → 模块 → 功能点 ──
GROUPS = [
    {
        "label": "识别与指南",
        "modules": [
            {"label": "图像采集", "leaves": ["相机拍照", "相册选择", "系统拍照", "自动识别"]},
            {"label": "识别与结果", "leaves": ["AI识别", "置信度", "候选结果", "处理建议"]},
            {"label": "分类指南", "leaves": ["四类指南", "关键词搜索", "类别筛选", "展开详情"]},
        ],
    },
    {
        "label": "记录与统计",
        "modules": [
            {"label": "识别记录", "leaves": ["本机历史", "最近结果", "今日计数", "累计计数"]},
            {"label": "数据统计", "leaves": ["时间范围", "总览指标", "分类占比", "每日识别", "热门物品"]},
        ],
    },
    {
        "label": "系统管理",
        "modules": [
            {"label": "界面设置", "leaves": ["深色主题", "浅色主题", "中英双语", "多端适配"]},
            {"label": "运行状态", "leaves": ["服务连接", "模型状态", "失败重试"]},
        ],
    },
]

# ── 几何参数 ──
ROOT_W, ROOT_H = 860, 200
GROUP_W, GROUP_H = 300, 130
MODULE_W, MODULE_H = 280, 120
LEAF_W, LEAF_H = 96, 300
LEAF_GAP = 22
MODULE_GAP = 70
GROUP_GAP = 170

ROOT_Y = 110
GROUP_Y = 490
MODULE_Y = 850
LEAF_Y = 1210

ROOT_BUS_Y = 385
GROUP_BUS_Y = 745
LEAF_BUS_Y = 1085


def est(text: str, size: float) -> float:
    """粗略估算文本宽度（中文按 1 个字宽，英文按 0.55 个字宽）。"""
    w = 0.0
    for ch in text:
        w += size if ord(ch) > 127 else size * 0.56
    return w


def fit_size(text, box_w, max_size, min_size=16):
    size = max_size
    while size > min_size and est(text, size) > box_w - 16:
        size -= 1
    return size


# 计算各层级横坐标，保证叶子按顺序排布
def layout():
    groups = []
    x_cursor = 30
    for g in GROUPS:
        gx0 = x_cursor
        mods = []
        for m in g["modules"]:
            leaves = []
            for i, leaf in enumerate(m["leaves"]):
                cx = x_cursor + LEAF_W / 2
                leaves.append({"label": leaf, "cx": cx})
                x_cursor += LEAF_W + LEAF_GAP
            # 去掉最后一个叶子后的多余间隔
            x_cursor -= LEAF_GAP
            mw = MODULE_W
            m_cx = (leaves[0]["cx"] + leaves[-1]["cx"]) / 2
            mods.append({"label": m["label"], "leaves": leaves, "cx": m_cx})
            x_cursor += MODULE_GAP
        x_cursor -= MODULE_GAP
        gw = GROUP_W
        # 组中心 = 第一个模块中心与最后一个模块中心的平均值
        g_cx = (mods[0]["cx"] + mods[-1]["cx"]) / 2
        groups.append({"label": g["label"], "modules": mods, "cx": g_cx})
        x_cursor += GROUP_GAP
    # 整体居中
    content_w = x_cursor - GROUP_GAP - 30
    offset = (W - content_w) / 2 - 30
    for g in groups:
        g["cx"] += offset
        for m in g["modules"]:
            m["cx"] += offset
            for l in m["leaves"]:
                l["cx"] += offset
    return groups


groups = layout()
root_cx = W / 2

parts = []
add = parts.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def rect(x, y, w, h, fill=BLUE, rx=0, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ''
    add(f'<rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}/>')


def line(x1, y1, x2, y2, width=3, color=BLUE):
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')


def text(x, y, value, size, weight=600, fill=WHITE, anchor="middle", family=FONT):
    add(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{html.escape(value)}</text>')


# ── 连线（先画线再画框） ──
# 根 → 组
root_bottom = ROOT_Y + ROOT_H
line(root_cx, root_bottom, root_cx, ROOT_BUS_Y)
line(groups[0]["cx"], ROOT_BUS_Y, groups[-1]["cx"], ROOT_BUS_Y)
for g in groups:
    line(g["cx"], ROOT_BUS_Y, g["cx"], GROUP_Y)

# 组 → 模块
for g in groups:
    g_bottom = GROUP_Y + GROUP_H
    line(g["cx"], g_bottom, g["cx"], GROUP_BUS_Y)
    line(g["modules"][0]["cx"], GROUP_BUS_Y, g["modules"][-1]["cx"], GROUP_BUS_Y)
    for m in g["modules"]:
        line(m["cx"], GROUP_BUS_Y, m["cx"], MODULE_Y)

# 模块 → 叶
for g in groups:
    for m in g["modules"]:
        m_bottom = MODULE_Y + MODULE_H
        line(m["cx"], m_bottom, m["cx"], LEAF_BUS_Y)
        line(m["leaves"][0]["cx"], LEAF_BUS_Y, m["leaves"][-1]["cx"], LEAF_BUS_Y)
        for l in m["leaves"]:
            line(l["cx"], LEAF_BUS_Y, l["cx"], LEAF_Y)

# ── 根节点 ──
rect(root_cx - ROOT_W / 2, ROOT_Y, ROOT_W, ROOT_H)
text(root_cx, ROOT_Y + 95, "GreenEye 垃圾分类识别系统", 48, 800)
text(root_cx, ROOT_Y + 152, "Web 端 · 微信小程序", 30, 400, "#EAF1FF")

# ── 一级模块 ──
for g in groups:
    rect(g["cx"] - GROUP_W / 2, GROUP_Y, GROUP_W, GROUP_H)
    size = fit_size(g["label"], GROUP_W, 42)
    text(g["cx"], GROUP_Y + GROUP_H / 2 + size * 0.35, g["label"], size, 700)

# ── 二级模块 ──
for g in groups:
    for m in g["modules"]:
        rect(m["cx"] - MODULE_W / 2, MODULE_Y, MODULE_W, MODULE_H)
        size = fit_size(m["label"], MODULE_W, 36)
        text(m["cx"], MODULE_Y + MODULE_H / 2 + size * 0.35, m["label"], size, 700)

# ── 功能点（竖排文字） ──
for g in groups:
    for m in g["modules"]:
        for l in m["leaves"]:
            x = l["cx"] - LEAF_W / 2
            rect(x, LEAF_Y, LEAF_W, LEAF_H)
            # 竖排：每个字单独一行，居中
            chars = list(l["label"])
            size = fit_size(l["label"], LEAF_W - 8, 34, 20)
            n = len(chars)
            line_h = size * 1.28
            total_h = n * line_h
            start_y = LEAF_Y + LEAF_H / 2 - total_h / 2 + size * 0.9
            for i, ch in enumerate(chars):
                text(l["cx"], start_y + i * line_h, ch, size, 600)

add("</svg>")
out = Path(__file__).with_name("framework_v4.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, "size", W, H)
