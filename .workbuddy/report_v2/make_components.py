# -*- coding: utf-8 -*-
"""GreenEye 后端组件图。"""
from pathlib import Path
import html

W, H = 3000, 1760
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
BLUE = "#4472C4"
BLUE_D = "#2F5597"
GREY = "#7F8C8D"
INK = "#1F3864"
SUB = "#44546A"
LINE = "#8C9BAE"
GREEN = "#70AD47"
GREEN_D = "#4F7D2E"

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


def text(x, y, v, size=26, weight=400, fill=INK, anchor="start"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(v)}</text>')
    return ""


def comp(x, y, w, h, name, kind, fill="#FFFFFF", stroke=BLUE, tcolor=INK, kind_color=GREY, name_size=27):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
    add(f'<rect x="{x+16}" y="{y+14}" width="26" height="20" rx="3" fill="{stroke}"/>')
    add(f'<rect x="{x+40}" y="{y+26}" width="20" height="16" rx="3" fill="{stroke}" opacity="0.55"/>')
    text(x + 72, y + 36, kind, 20, 600, kind_color)
    text(x + 16, y + 82, name, name_size, 700, tcolor)


def group(x, y, w, h, title, stroke=BLUE, fill="#F3F6FB"):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-dasharray="16 10"/>')
    text(x + 26, y + 50, title, 32, 800, stroke)


def arrow(x1, y1, x2, y2):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')


add(text(120, 96, "GreenEye 后端组件图", 56, 800, INK))
add(text(W - 120, 96, "recognition · knowledge · statistics · shared", 30, 500, GREY, "end"))

# 模块框
group(110, 180, 900, 720, "recognition 识别模块")
group(110, 950, 900, 700, "knowledge 知识模块")
group(1120, 180, 900, 720, "statistics 统计模块")
group(1120, 950, 900, 700, "shared / Bootstrap 共享基础设施")
group(2140, 180, 740, 1470, "外部与数据", stroke=GREEN, fill="#EAF3E1")

# recognition
comp(160, 260, 390, 105, "RecognizeImage", "应用服务 · 识别用例")
comp(610, 260, 360, 105, "RecognitionRecord", "领域对象")
comp(160, 430, 390, 105, "ConvNeXtClassifier", "ImageClassifier 实现")
comp(610, 430, 360, 105, "SqlRecognitionRepository", "Repository 实现", name_size=23)
comp(370, 640, 390, 100, "recognition 路由", "POST /predict · /predict/upload")
arrow(355, 430, 355, 365)          # classifier → recognize
arrow(790, 430, 790, 365)          # repo → recognize
arrow(565, 640, 565, 535)          # route → repo? (底向上)
arrow(470, 640, 470, 365) if False else None

# knowledge
comp(160, 1030, 390, 105, "Knowledge", "应用服务 · 指南检索")
comp(610, 1030, 360, 105, "WasteGuide", "领域对象")
comp(370, 1250, 390, 105, "JsonGuideRepository", "GuideRepository 实现")
comp(370, 1480, 390, 100, "knowledge 路由", "GET /guides · /categories · /labels")
arrow(565, 1250, 565, 1150)        # repo → knowledge
arrow(565, 1480, 565, 1355)        # route → repo

# statistics
comp(1170, 260, 390, 105, "Statistics", "应用服务 · 统计汇总")
comp(1620, 260, 360, 105, "DateRange", "领域对象")
comp(1170, 430, 390, 105, "SqlStatisticsReader", "StatisticsReader 实现")
comp(1620, 430, 360, 105, "统计路由", "GET /stats · /stats/export")
arrow(1365, 430, 1365, 365)        # reader → statistics
arrow(1800, 430, 1800, 365)        # route → statistics? no: route should go to statistics
arrow(1800, 430, 1560, 330) if False else None
add(f'<line x1="1620" y1="482" x2="1560" y2="482" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')

# shared
comp(1170, 1030, 390, 105, "Container", "组合根 · 依赖注入")
comp(1620, 1030, 360, 105, "Settings / Services", "配置与请求服务定位")
comp(1170, 1250, 390, 105, "database / migrate", "SQLAlchemy · Alembic")
comp(1620, 1250, 360, 105, "Log（ORM 模型）", "recognition_log")
comp(1370, 1480, 390, 100, "create_app", "FastAPI 应用 · 异常处理")
arrow(1365, 1250, 1365, 1135)      # database → container
arrow(1800, 1250, 1800, 1135)      # Log → settings
arrow(1565, 1480, 1565, 1355)      # create_app → Log

# 外部与数据
comp(2200, 260, 620, 120, "ConvNeXt-Base 模型", "ModelScope · 265 类 · MPS/CUDA/CPU", stroke=GREEN, tcolor=GREEN_D, kind_color=GREEN_D)
comp(2200, 470, 620, 120, "data/guides.json + translations.json", "物品指南 · 中英双语", stroke=GREEN, tcolor=GREEN_D, kind_color=GREEN_D, name_size=25)
comp(2200, 680, 620, 120, "data/model_labels.json", "模型标签顺序", stroke=GREEN, tcolor=GREEN_D, kind_color=GREEN_D)
comp(2200, 890, 620, 120, "greeneye_stats.db", "SQLite：recognition_log", stroke=GREEN, tcolor=GREEN_D, kind_color=GREEN_D)
comp(2200, 1100, 620, 120, "前端（Web / 小程序）", "REST 调用 /api/*", stroke=GREEN, tcolor=GREEN_D, kind_color=GREEN_D)

# 跨模块：RecognizeImage → Knowledge（经模块边界外缘绕行）
add(f'<polyline points="160,300 60,300 60,1010 160,1010" fill="none" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')
text(20, 640, "查指南", 22, 500, SUB)
# Statistics → Knowledge
add(f'<polyline points="1365,820 1365,900 1300,900 1300,1500 760,1500" fill="none" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')
text(1330, 890, "翻译/类别", 21, 500, SUB)
# 外部连接
add(f'<line x1="2050" y1="320" x2="2140" y2="320" stroke="{LINE}" stroke-width="5" marker-end="url(#ar)"/>')

add("</svg>")
out = Path(__file__).with_name("components_v4.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
