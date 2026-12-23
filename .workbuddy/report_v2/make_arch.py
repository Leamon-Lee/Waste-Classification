# -*- coding: utf-8 -*-
"""GreenEye 系统总体架构图（分层架构，聚焦清晰可读）。"""
from pathlib import Path
import html

W, H = 1600, 850
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"; BLUE_D = "#2F5597"; BLUE_L = "#DCE6F5"
GREEN = "#70AD47"; GREEN_D = "#4F7D2E"; GREEN_L = "#EAF3E1"
GREY = "#7F8C8D"; INK = "#1F3864"; SUB = "#44546A"; LINE = "#8C9BAE"

svg = []; add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 Z" fill="%s"/></marker></defs>' % LINE)
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

def esc(s): return html.escape(str(s))
def text(x, y, v, size=15, weight=400, fill=INK, anchor="start"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(v)}</text>')
    return ""

def box(x, y, w, h, title, sub="", fill=BLUE, tcolor="#FFFFFF", scolor="#EAF1FF", r=10, ts=16, ss=12):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
    if sub:
        text(x + w/2, y + h/2 - 4, title, ts, 700, tcolor, "middle")
        text(x + w/2, y + h/2 + 18, sub, ss, 400, scolor, "middle")
    else:
        text(x + w/2, y + h/2 + ts*0.35, title, ts, 700, tcolor, "middle")

def layer(y, h, label, color=BLUE_L, border="#A6C0E8"):
    add(f'<rect x="20" y="{y}" width="{W-40}" height="{h}" rx="12" fill="{color}" stroke="{border}" stroke-width="2"/>')
    text(38, y + h/2 + 6, label, 19, 800, BLUE_D, "start")

add(text(30, 40, "GreenEye 系统总体架构", 28, 800, INK))
add(text(W-30, 40, "Web 端 + 微信小程序 · FastAPI · PyTorch · SQLite", 14, 500, GREY, "end"))

# 表现层
y0, h0 = 62, 190
layer(y0, h0, "表现层")
# Web
add(f'<rect x="120" y="{y0+16}" width="640" height="{h0-32}" rx="10" fill="{GREEN_L}" stroke="{GREEN}" stroke-width="2"/>')
text(440, y0 + 46, "Web 端（浏览器）", 17, 700, GREEN_D, "middle")
web = [("index.html", "识别页"), ("app.js", "采集 / 历史"), ("stats.html", "统计页"), ("style.css", "主题 / 响应式")]
for i, (n, d) in enumerate(web):
    x = 136 + i * 156
    add(f'<rect x="{x}" y="{y0+62}" width="146" height="78" rx="6" fill="#FFFFFF" stroke="{GREEN}" stroke-width="1.5"/>')
    text(x + 73, y0 + 94, n, 14, 700, GREEN_D, "middle")
    text(x + 73, y0 + 120, d, 12, 400, SUB, "middle")
# 小程序
add(f'<rect x="800" y="{y0+16}" width="680" height="{h0-32}" rx="10" fill="{GREEN_L}" stroke="{GREEN}" stroke-width="2"/>')
text(1140, y0 + 46, "微信小程序（四页 tabBar）", 17, 700, GREEN_D, "middle")
mini = [("识别页", "相机 / 相册"), ("指南页", "搜索 / 筛选"), ("统计页", "环图 / 排行"), ("我的页", "本机历史")]
for i, (n, d) in enumerate(mini):
    x = 816 + i * 162
    add(f'<rect x="{x}" y="{y0+62}" width="152" height="78" rx="6" fill="#FFFFFF" stroke="{GREEN}" stroke-width="1.5"/>')
    text(x + 76, y0 + 94, n, 15, 700, GREEN_D, "middle")
    text(x + 76, y0 + 120, d, 12, 400, SUB, "middle")

# 接口层
y1, h1 = y0 + h0 + 26, 82
layer(y1, h1, "接口层", "#E8EEF7", "#A6C0E8")
text(140, y1 + 31, "REST / JSON · /api/v1 与 /api 双前缀 · ?lang=en|zh · Pydantic 校验 · 统一异常处理（400/422/500）", 13, 500, SUB)
eps = ["POST /predict", "POST /predict/upload", "GET /guides · /categories · /labels", "GET /stats · /stats/export", "GET /health"]
for i, ep in enumerate(eps):
    x = 140 + i * 292
    add(f'<rect x="{x}" y="{y1+42}" width="280" height="30" rx="6" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.5"/>')
    text(x + 140, y1 + 61, ep, 11, 600, BLUE_D, "middle")

# 应用层
y2, h2 = y1 + h1 + 26, 118
layer(y2, h2, "应用层")
box(140, y2 + 18, 330, 82, "RecognizeImage", "识别用例：推理 → 指南 → 记录", BLUE, ts=16, ss=12)
box(490, y2 + 18, 290, 82, "Knowledge", "指南检索 · 名称/类别本地化", BLUE, ts=16, ss=12)
box(800, y2 + 18, 330, 82, "Statistics", "统计汇总 · 导出 · 本地化", BLUE, ts=16, ss=12)
box(1150, y2 + 18, 310, 82, "Container", "组合根：依赖注入与配置", BLUE, ts=15, ss=12)

# 领域模型层
y3, h3 = y2 + h2 + 26, 104
layer(y3, h3, "领域层", "#E8EEF7", "#A6C0E8")
dom = [("Confidence", "≥50% 识别 / ≥5% 记录"), ("Prediction", "标签 + 置信度"),
       ("RecognitionRecord", "识别记录"), ("WasteGuide", "名称·类别·提示"), ("DateRange", "1–365 天边界")]
for i, (t, s) in enumerate(dom):
    x = 140 + i * 286
    add(f'<rect x="{x}" y="{y3+18}" width="270" height="68" rx="8" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.5"/>')
    text(x + 138, y3 + 48, t, 14, 700, BLUE_D, "middle")
    text(x + 138, y3 + 70, s, 12, 400, GREY, "middle")

# 基础设施与数据层
y4, h4 = y3 + h3 + 26, 136
layer(y4, h4, "数据层", "#F3F6FB", "#A6C0E8")
box(140, y4 + 20, 320, 96, "ConvNeXtClassifier", "ConvNeXt-Base · 265 类 · MPS/CUDA/CPU", BLUE_D, ts=14, ss=11)
box(480, y4 + 20, 290, 96, "JsonGuideRepository", "guides.json · translations.json", BLUE_D, ts=14, ss=11)
box(790, y4 + 20, 320, 96, "SQLAlchemy + SQLite", "recognition_log · Alembic 迁移", BLUE_D, ts=14, ss=11)
box(1130, y4 + 20, 330, 96, "shared：database/Settings", "Session · WAL · synchronous=NORMAL", BLUE_D, ts=14, ss=11)

# 箭头
def arrow_v(x, y1, y2):
    add(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{LINE}" stroke-width="2.5" marker-end="url(#ar)"/>')

arrow_v(400, y0 + h0, y1)
arrow_v(1100, y0 + h0, y1)
for x in (260, 560, 900, 1280):
    arrow_v(x, y1 + h1, y2)
arrow_v(300, y2 + h2, y3)
arrow_v(970, y2 + h2, y3)
arrow_v(300, y3 + h3, y4)
arrow_v(970, y3 + h3, y4)
add("</svg>")
out = Path(__file__).with_name("architecture_v5.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
