# -*- coding: utf-8 -*-
"""GreenEye 部署图。"""
from pathlib import Path
import html

W, H = 2600, 1500
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"
BLUE_D = "#2F5597"
BLUE_L = "#DCE6F5"
GREEN = "#70AD47"
GREEN_D = "#4F7D2E"
GREEN_L = "#EAF3E1"
GREY = "#7F8C8D"
INK = "#1F3864"
SUB = "#44546A"
LINE = "#8C9BAE"
ORANGE = "#ED7D31"
ORANGE_L = "#FDEBDD"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="{LINE}"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def esc(s):
    return html.escape(str(s))


def text(x, y, v, size=30, weight=400, fill=INK, anchor="start"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(v)}</text>')
    return ""


def node(x, y, w, h, title, lines=(), fill="#FFFFFF", stroke=BLUE, tcolor=INK, r=16, title_size=30):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="4"/>')
    text(x + w / 2, y + 48, title, title_size, 700, tcolor, "middle")
    for i, line in enumerate(lines):
        text(x + w / 2, y + 96 + i * 38, line, 24, 400, SUB, "middle")


add(text(120, 96, "GreenEye 部署图", 56, 800, INK))
add(text(W - 120, 96, "Docker Compose · 单机部署", 30, 500, GREY, "end"))

# 开发者设备
node(120, 260, 360, 170, "开发者电脑", ["微信开发者工具", "导入 frontend/miniprogram"], fill=GREEN_L, stroke=GREEN, tcolor=GREEN_D)
node(120, 620, 360, 170, "手机微信", ["真机预览 / 正式版", "配置 HTTPS 域名"], fill=GREEN_L, stroke=GREEN, tcolor=GREEN_D)

# 客户端（Web 浏览器）
node(600, 260, 380, 170, "客户端", ["Web 端（浏览器）", "index.html / stats.html"], fill="#FFFFFF")
node(600, 620, 380, 170, "客户端", ["微信小程序", "四页 tabBar"], fill="#FFFFFF")

# 主机（Docker）
add(f'<rect x="1100" y="200" width="1340" height="1080" rx="22" fill="#F3F6FB" stroke="{BLUE}" stroke-width="4"/>')
text(1140, 264, "服务器（Docker Host）", 40, 800, BLUE_D)
text(1140, 312, "docker compose up -d --build  ·  uvicorn server:app host=0.0.0.0 port=8765", 26, 500, SUB)

# nginx / 反向代理
node(1180, 360, 440, 170, "反向代理（可选）", ["HTTPS / TLS 终止", "转发至 127.0.0.1:8765"], fill="#FFFFFF", stroke=ORANGE, tcolor="#B45309")
# FastAPI 容器
add(f'<rect x="1700" y="360" width="680" height="660" rx="18" fill="{BLUE}" />')
text(2040, 412, "FastAPI 应用容器", 36, 700, "#FFFFFF", "middle")
text(2040, 456, "server.py（uvicorn）", 25, 400, "#EAF1FF", "middle")
for i, line in enumerate(["GET /  ·  /stats  ·  /static/*", "POST /api/predict  ·  /api/predict/upload", "GET /api/guides  ·  /api/categories  ·  /api/labels", "GET /api/stats  ·  /api/stats/export", "GET /api/health", "Pydantic 校验 · 统一异常处理"]):
    text(1740, 520 + i * 46, line, 25, 400, "#FFFFFF")
add(f'<rect x="1740" y="820" width="600" height="160" rx="14" fill="#FFFFFF" opacity="0.95"/>')
text(2040, 866, "模型：ConvNeXt-Base（265 类）", 27, 700, BLUE_D, "middle")
text(2040, 910, "推理设备：MPS / CUDA / CPU", 24, 400, SUB, "middle")
text(2040, 950, "启动时加载并预热模型", 24, 400, SUB, "middle")

# 数据卷
node(1180, 660, 440, 220, "Docker 数据卷", ["greeneye_stats.db", "（SQLite：recognition_log）", "Alembic 迁移 001_recognition"], fill="#FFFFFF", stroke=BLUE_D, tcolor=BLUE_D)
node(1180, 950, 440, 220, "数据目录（只读挂载）", ["data/guides.json", "data/translations.json", "data/model_labels.json"], fill="#FFFFFF", stroke=BLUE_D, tcolor=BLUE_D)

# 连线
add(f'<line x1="480" y1="345" x2="600" y2="345" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8" marker-end="url(#ar)"/>')
text(492, 325, "调试", 22, 500, SUB)
add(f'<line x1="480" y1="705" x2="600" y2="705" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8" marker-end="url(#ar)"/>')
text(492, 685, "真机", 22, 500, SUB)
add(f'<line x1="980" y1="345" x2="1180" y2="445" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')
text(1062, 330, "HTTPS", 22, 500, SUB)
add(f'<line x1="980" y1="705" x2="1100" y2="705" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')
text(1000, 685, "HTTPS", 22, 500, SUB)
add(f'<line x1="1620" y1="445" x2="1700" y2="445" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')
text(1630, 425, "8765", 22, 500, SUB)
add(f'<line x1="1700" y1="780" x2="1620" y2="780" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8"/>')
text(1628, 764, "WAL", 22, 500, SUB)
add(f'<line x1="1700" y1="1060" x2="1620" y2="1060" stroke="{LINE}" stroke-width="5" stroke-dasharray="12 8"/>')
text(1630, 1044, "读取", 22, 500, SUB)

add("</svg>")
out = Path(__file__).with_name("deploy_v4.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
