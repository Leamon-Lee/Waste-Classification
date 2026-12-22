# -*- coding: utf-8 -*-
"""Generate the GreenEye architecture diagram (SVG)."""
from pathlib import Path

W, H = 3000, 2100
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"
DARK = "#1F3864"
BLUE = "#4472C4"
LIGHT = "#F2F6FC"
MID = "#5B8BD0"
WHITE = "#FFFFFF"
MUTED = "#D9E9FF"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8"
          orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="{BLUE}"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def text(x, y, value, size=36, weight=400, fill=DARK, anchor="middle"):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}">{value}</text>')


def box(x, y, w, h, title, lines=(), fill=BLUE, title_size=46, line_size=33):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="10"/>')
    if lines:
        # Title sits in the upper half; detail lines below it.
        title_y = y + h * 0.40
        text(x + w / 2, title_y, title, title_size, 700, WHITE)
        start = y + h * 0.62
        for i, line in enumerate(lines):
            text(x + w / 2, start + i * (line_size + 10), line, line_size, 400, "#EDF4FF")
    else:
        text(x + w / 2, y + h / 2 + title_size * 0.34, title, title_size, 700, WHITE)


def band(y0, y1):
    add(f'<rect x="48" y="{y0}" width="2904" height="{y1-y0}" rx="18" fill="{LIGHT}" stroke="#C8D8EF" stroke-width="3"/>')


def layer_label(y0, y1, lines):
    x, w = 76, 220
    add(f'<rect x="{x}" y="{y0}" width="{w}" height="{y1-y0}" rx="12" fill="{DARK}"/>')
    n = len(lines)
    first = (y0 + y1) / 2 - (n - 1) * 28 + 16
    for i, line in enumerate(lines):
        text(x + w / 2, first + i * 56, line, 42, 700, WHITE)


def arrow(x1, y1, x2, y2, label=None, lx=None, ly=None):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="6" '
        f'marker-end="url(#arrow)"/>')
    if label:
        text(lx if lx is not None else (x1 + x2) / 2 + 24,
             ly if ly is not None else (y1 + y2) / 2 + 12, label, 28, 400, "#344563", "start")


text(92, 96, "GreenEye 系统总体架构", 62, 800, DARK, "start")
text(2908, 96, "v3.0", 40, 600, "#6B7C93", "end")

# Layer 1 — presentation
band(140, 450)
layer_label(140, 450, ["表现层"])
box(350, 178, 1220, 232, "Web 端", ["识别页 / 统计页", "响应式布局 · 中英文 · 深/浅主题"], MID, 52, 35)
box(1660, 178, 1270, 232, "微信小程序", ["识别 / 指南 / 统计 / 我的 四页 tabBar", "原生相机 · 相册 · Canvas · 主题/语言"], MID, 52, 35)

# Layer 2 — API
band(490, 720)
layer_label(490, 720, ["接口层"])
box(350, 520, 2580, 170, "FastAPI 路由层", [
    "REST API：/api/v1（兼容 /api） · JSON 与 multipart 上传 · lang/days 参数",
    "统一异常处理 · 静态资源托管 · OpenAPI 文档",
], BLUE, 48, 33)

# Layer 3 — application
band(760, 1070)
layer_label(760, 1070, ["应用层"])
box(350, 806, 820, 226, "识别应用 RecognizeImage", ["图片校验 · 模型推理", "指南匹配 · 条件写日志"], BLUE, 44, 34)
box(1210, 806, 820, 226, "知识服务 Knowledge", ["指南查询与搜索", "名称 / 类别本地化"], BLUE, 44, 34)
box(2070, 806, 860, 226, "统计服务 Statistics", ["时间范围汇总", "分类 / 趋势 / 排行 / 导出"], BLUE, 44, 34)

# Layer 4 — domain + infrastructure
band(1110, 1550)
layer_label(1110, 1550, ["领域与", "基础设施层"])
box(350, 1140, 2580, 130, "领域模型：Confidence · Prediction · RecognitionRecord · WasteGuide · DateRange",
    (), "#6A8FD0", 38, 30)
# infrastructure boxes
infra = [
    ("模型推理", ("ConvNeXtClassifier",)),
    ("识别记录仓库", ("SqlRecognitionRepository",)),
    ("指南仓库", ("JsonGuideRepository",)),
    ("统计读取器", ("SqlStatisticsReader",)),
    ("数据库与迁移", ("SQLAlchemy / Alembic",)),
]
ix, iw, igap = 350, 492, 33
for i, (title, lines) in enumerate(infra):
    x = ix + i * (iw + igap)
    box(x, 1320, iw, 190, title, list(lines), "#5279C3", 38, 29)

# Layer 5 — data & model
band(1590, 1930)
layer_label(1590, 1930, ["数据与模型"])
data = [
    ("ConvNeXt-Base 模型", ("ModelScope · 265 类", "MPS / CUDA / CPU")),
    ("双语指南数据", ("guides.json", "translations.json")),
    ("SQLite 统计库", ("greeneye_stats.db", "recognition_log · WAL")),
    ("本机历史", ("localStorage / 微信存储", "≥50% · 最近 50 条")),
]
dx, dw, dg = 350, 615, 40
for i, (title, lines) in enumerate(data):
    box(dx + i * (dw + dg), 1622, dw, 190, title, list(lines), "#2E75B6", 42, 30)

# Inter-layer arrows
for y1, y2, label in [
    (450, 490, "REST / JSON"),
    (720, 760, "调用应用服务"),
    (1070, 1110, "依赖接口（Protocol）"),
    (1550, 1590, "适配与持久化"),
]:
    arrow(1500, y1 + 4, 1500, y2 - 4, label, 1528, (y1 + y2) / 2 + 10)

text(92, 2035, "部署：Uvicorn 单 worker（模型常驻、推理加锁） · Docker Compose · 可选 Nginx HTTPS 反向代理 · GREENEYE_DB 可配置", 32, 400, "#44546A", "start")
text(92, 2085, "组合根：bootstrap.py 统一装配 Settings、Container、数据库会话、模型、仓库与事务边界", 30, 400, "#6A7B90", "start")

add('</svg>')
out = Path(__file__).parent / "architecture_v3.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
