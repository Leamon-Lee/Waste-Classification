# -*- coding: utf-8 -*-
"""Generate a code-backed backend component diagram for GreenEye (figure 8-1)."""
from html import escape
from pathlib import Path

W, H = 3000, 1760
FONT = "Microsoft YaHei, Microsoft YaHei UI, SimHei, sans-serif"

INK = "#17233D"
MUTED = "#516174"
WHITE = "#FFFFFF"
BLUE = "#2F5597"
BLUE_DARK = "#1F3864"
GREEN = "#047857"
PURPLE = "#5B4B9A"
SLATE = "#475569"
EXTERNAL = "#3F6422"
EXTERNAL_STROKE = "#70AD47"

rec, rec_fill = "#2F5597", "#F4F8FE"
know, know_fill = "#047857", "#F1F9F5"
stat, stat_fill = "#5B4B9A", "#F7F5FD"
shared, shared_fill = "#475569", "#F5F7FA"

svg = []
add = svg.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add('''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="#344662"/>
  </marker>
  <marker id="arrow-dashed" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto" markerUnits="strokeWidth">
    <path d="M0,0 L10,5 L0,10 Z" fill="#6A7C95"/>
  </marker>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')


def esc(s):
    return escape(str(s), quote=False)


def text(x, y, s, size=30, weight=400, fill=INK, anchor="start", italic=False, spacing=None):
    extra = ' font-style="italic"' if italic else ""
    ls = f' letter-spacing="{spacing}"' if spacing is not None else ""
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{extra}{ls}>{esc(s)}</text>')


def rect(x, y, w, h, fill="white", stroke=None, sw=3, rx=12, dash=None):
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{stroke_attr}{dash_attr}/>')


def panel(x, y, w, h, title, color, fill):
    rect(x, y, w, h, fill=fill, stroke=color, sw=4, rx=24, dash="14 10")
    text(x + 28, y + 52, title, 44, 700, color)


def component(x, y, w, h, title, lines, color, title_size=34, line_size=26, left=False, line_gap=31,
              fill="#fff"):
    rect(x, y, w, h, fill=fill, stroke=color, sw=3, rx=14)
    if left:
        text(x + 20, y + 43, title, title_size, 700, INK, "start")
        for i, line in enumerate(lines):
            text(x + 20, y + 43 + 34 + i * line_gap, line, line_size, 400, MUTED, "start")
    else:
        text(x + w / 2, y + 43, title, title_size, 700, INK, "middle")
        for i, line in enumerate(lines):
            text(x + w / 2, y + 43 + 34 + i * line_gap, line, line_size, 400, MUTED, "middle")


def arrow(x1, y1, x2, y2, color="#344662", dashed=False, sw=5):
    dash = ' stroke-dasharray="11 8"' if dashed else ""
    marker = "arrow-dashed" if dashed else "arrow"
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{dash} '
        f'marker-end="url(#{marker})"/>')


def arrow_label(x, y, s, size=27, fill="#263A5A", anchor="middle"):
    # small white plate so the label remains readable when it lies across an arrow line
    w = len(s) * size * 0.86 + 16
    add(f'<rect x="{x - w / 2}" y="{y - size}" width="{w}" height="{size + 10}" rx="6" fill="#fff" opacity="0.94"/>')
    text(x, y, s, size, 500, fill, anchor)


# Title and app banner
text(72, 76, "GreenEye 后端组件图", 58, 800, BLUE_DARK)
text(2928, 74, "FastAPI · DDD · Protocol · Dependency Injection", 29, 500, "#6B7C93", "end")
rect(70, 108, 2860, 98, fill=BLUE_DARK, rx=16)
text(98, 151, "main.create_app · FastAPI 应用装配", 37, 700, WHITE)
text(98, 188, "lifespan → Container.start()；挂载 /api/v1 与 /api、静态资源 /、/stats；统一异常处理；/health", 28, 400, "#D9E5F6")

# Module panels
panel(70, 232, 890, 1010, "recognition 识别模块", rec, rec_fill)
panel(1055, 232, 890, 1010, "knowledge 知识模块", know, know_fill)
panel(2040, 232, 890, 1010, "statistics 统计模块", stat, stat_fill)

# Routers
component(96, 295, 838, 90, "recognition.router",
          ["POST /predict · /predict/upload（lang；≤10 MiB）"],
          rec, title_size=36, line_size=25)
component(1081, 295, 838, 90, "knowledge.router",
          ["GET /labels · /categories · /guides · /guides/search · /guides/{label}"],
          know, title_size=36, line_size=25)
component(2066, 295, 838, 90, "statistics.router",
          ["GET /stats · /stats/export（days 1–365；lang）"],
          stat, title_size=36, line_size=25)

# Application services
component(96, 420, 838, 115, "RecognizeImage",
          ["execute(raw, lang) → 识别结果 · top_predictions"], rec, title_size=37, line_size=26)
component(1081, 420, 838, 115, "Knowledge",
          ["lookup · search · categories · category"], know, title_size=37, line_size=26)
component(2066, 420, 838, 115, "Statistics",
          ["summary(days, lang) · export(days, lang)"], stat, title_size=37, line_size=26)

# Domain / ports panels (two columns)
for x0, color in ((96, rec), (1081, know), (2066, stat)):
    rect(x0, 570, 838, 230, fill="#F8FAFC", stroke=color, sw=3, rx=14)
    add(f'<line x1="{x0 + 419}" y1="590" x2="{x0 + 419}" y2="780" stroke="#CBD5E1" stroke-width="2"/>')
    text(x0 + 22, 601, "domain / ports", 23, 600, "#6B7C93")


def proto_block(x0, y0, color, first, first_method, second, second_method):
    text(x0 + 22, y0 + 65, "«Protocol»", 24, 500, "#6B7C93")
    text(x0 + 22, y0 + 104, first, 33, 700, INK)
    text(x0 + 22, y0 + 137, first_method, 24, 400, MUTED)
    text(x0 + 22, y0 + 181, second, 32, 700, INK)
    text(x0 + 22, y0 + 213, second_method, 24, 400, MUTED)


def domain_block(x0, y0, color, first, first_sub, second, second_sub=None, third=None, first_sub_size=24):
    text(x0 + 22, y0 + 65, "domain", 24, 500, "#6B7C93")
    text(x0 + 22, y0 + 104, first, 33, 700, INK)
    text(x0 + 22, y0 + 137, first_sub, first_sub_size, 400, MUTED)
    if third is None:
        text(x0 + 22, y0 + 181, second, 31, 700, INK)
        if second_sub:
            text(x0 + 22, y0 + 213, second_sub, 24, 400, MUTED)
    else:
        text(x0 + 22, y0 + 178, second, 29, 700, INK)
        text(x0 + 22, y0 + 213, third, 29, 700, INK)


proto_block(96, 570, rec, "ImageClassifier", "classify(bytes) → list[Prediction]",
            "RecognitionRepository", "add(record) → None")
domain_block(515, 570, rec, "Confidence", "recognized ≥50% · recordable ≥5%",
             "Prediction", third="RecognitionRecord", first_sub_size=22)
text(1103, 635, "«Protocol»", 24, 500, "#6B7C93")
text(1103, 674, "GuideRepository", 33, 700, INK)
text(1103, 707, "category(key, lang) → str", 24, 400, MUTED)
text(1103, 783, "all(lang) → dict[str, WasteGuide]", 24, 400, MUTED)

domain_block(1535, 570, know, "WasteGuide", "label · name · category", "tips · icon · color")
text(2088, 635, "«Protocol»", 24, 500, "#6B7C93")
text(2088, 674, "StatisticsReader", 33, 700, INK)
text(2088, 707, "summary(start, end) → dict", 24, 400, MUTED)
text(2088, 783, "export(start, end) → list[dict]", 24, 400, MUTED)
domain_block(2485, 570, stat, "DateRange", "days: 1–365", "bounds(now)", second_sub="→ (start, end)")

# Infrastructure boxes
component(96, 830, 409, 190, "ConvNeXtClassifier",
          ["ImageClassifier 实现", "Pillow：解码 / EXIF / 25MP", "Lock 串行 → GarbageClassifier",
           "Top-5 ≥0.5% · MPS/CUDA/CPU"], rec, title_size=31, line_size=24)
component(525, 830, 409, 190, "SqlRecognitionRepository",
          ["RecognitionRepository 实现", "add(record) → session.add(Log)", "confidence.value 保留 2 位",
           "Session 由 transaction() 提供"], rec, title_size=29, line_size=24)
component(1081, 830, 838, 170, "JsonGuideRepository",
          ["GuideRepository 实现 · 构造时读取 data/guides.json + translations.json",
           "校验 names / categories / tips 完整性 → 生成 zh/en 目录与类别别名",
           "all(lang) / category(key, lang)"], know, title_size=35, line_size=24)
component(2066, 830, 838, 190, "SqlStatisticsReader",
          ["StatisticsReader 实现 · SQLAlchemy 查询 Log",
           "summary：total / unique_items / avg_confidence / categories",
           "daily / top_items(20) · export：按时间倒序",
           "最多 10,000 条"], stat, title_size=35, line_size=24)

# External resources
rect(96, 1045, 409, 140, fill="#F1F8EC", stroke=EXTERNAL_STROKE, sw=4, rx=14)
text(300, 1080, "ConvNeXt-Base 模型", 31, 700, EXTERNAL, "middle")
text(300, 1113, "ModelScope · v1.0.2", 24, 400, EXTERNAL, "middle")
text(300, 1144, "iic/…image-classification_garbage", 21, 400, EXTERNAL, "middle")
text(300, 1174, "MPS > CUDA > CPU · 启动预热", 22, 400, EXTERNAL, "middle")
rect(1081, 1045, 838, 140, fill="#F1F8EC", stroke=EXTERNAL_STROKE, sw=4, rx=14)
text(1500, 1084, "data/guides.json · data/translations.json", 32, 700, EXTERNAL, "middle")
text(1500, 1120, "265 类双语指南 · names / categories / tips 完整性校验", 25, 400, EXTERNAL, "middle")
text(1500, 1156, "zh / en 目录与类别别名", 24, 400, EXTERNAL, "middle")

# Main solid dependencies
# router -> application service
for cx, color in ((515, rec), (1500, know), (2485, stat)):
    arrow(cx, 385, cx, 420, color=color)
# service -> domain/ports panel
for cx, color in ((515, rec), (1500, know), (2485, stat)):
    arrow(cx, 535, cx, 570, color=color)
# protocol implementation (dashed up)
arrow(300, 830, 300, 800, dashed=True, color="#6A7C95")
arrow(729, 830, 729, 800, dashed=True, color="#6A7C95")
arrow(1500, 830, 1500, 800, dashed=True, color="#6A7C95")
arrow(2485, 830, 2485, 800, dashed=True, color="#6A7C95")

# cross-module application dependencies
arrow(934, 486, 1081, 486, color=rec)
arrow_label(1008, 466, "lookup", 28)
arrow(2066, 486, 1919, 486, color=stat)
arrow_label(1992, 466, "本地化", 27)

# infrastructure -> external data / model
arrow(300, 1020, 300, 1045, color=rec)
arrow(1500, 1000, 1500, 1045, color=know)

# presentation (classification model) -> domain objects and repository -> shared Log
arrow(729, 1020, 729, 1276, color=rec)
arrow_label(729, 1188, "写入 Log", 27)
arrow(2485, 1020, 2485, 1276, color=stat)
arrow_label(2485, 1188, "读取 Log", 27)

# Shared data bar
rect(70, 1276, 2860, 100, fill=BLUE_DARK, rx=14)
text(98, 1318, "shared.database · Log ORM → SQLite recognition_log", 37, 700, WHITE)
text(98, 1356, "SQLAlchemy DeclarativeBase · idx_log_created(created_at) · Alembic 001_recognition · WAL / synchronous=NORMAL",
     27, 400, "#D9E5F6")

# Shared / bootstrap band
panel(70, 1405, 2860, 280, "shared / bootstrap 共享基础设施", shared, shared_fill)
component(96, 1465, 1204, 180, "Container（组合根）",
          ["构造：Knowledge(JsonGuideRepository) · database() · ConvNeXtClassifier",
           "RecognizeImage · SqlStatisticsReader · Statistics",
           "transaction() → SqlRecognitionRepository；start() → migrate(engine) + classifier.start()"],
          shared, title_size=35, line_size=25, left=True)
component(1325, 1465, 380, 180, "Services · Language",
          ["Depends(resolve) → Container", "app.state.services", "Language：en / zh"],
          shared, title_size=31, line_size=23)
component(1730, 1465, 260, 180, "Settings",
          ["GREENEYE_DB", "greeneye_stats.db", "（默认路径）"],
          shared, title_size=34, line_size=21)
component(2015, 1465, 855, 180, "database() · migrate()",
          ["database(path) → sessionmaker / engine · SQLite WAL",
           "migrate(engine) → Alembic upgrade head（001_recognition）",
           "synchronous=NORMAL · PRAGMA journal_mode=WAL"],
          shared, title_size=34, line_size=25)

# Footer / legend
text(72, 1730, "读图：实线箭头 = 调用 / 依赖；虚线箭头 = Protocol 实现；绿色 = 外部资源；灰色 = 共享基础设施。",
     27, 400, "#5B6B7A")
text(2924, 1730, "源码：backend/src/greeneye", 27, 400, "#6B7C93", "end")

add('</svg>')
out = Path(__file__).parent / "component_v5.svg"
out.write_text("\n".join(svg), encoding="utf-8")
print("wrote", out)
