# -*- coding: utf-8 -*-
"""Build the group topic-selection form from the provided example."""
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.worksheet.properties import PageSetupProperties

SRC = Path(r"C:\Users\yetaohao\Downloads\第0组-分组选题表.xlsx")
OUT = Path(r"F:\LessonFiles\2027Spring\RubbishingBin\Waste-Classification\resources\垃圾识别分类小程序-分组选题表.xlsx")

TOPIC = "垃圾识别分类小程序"

FEATURES = (
    "（1）图像采集与智能识别：支持浏览器摄像头实时拍照、本地图片上传和每3秒自动检测，"
    "调用 AI 模型对 265 类生活垃圾进行识别，返回垃圾类别、名称、置信度及候选结果。\n\n"
    "（2）分类处理指南：根据识别结果给出可回收物、有害垃圾、厨余垃圾、其他垃圾四大类，"
    "展示分类图标、投放提示和常见物品的专属处理建议。\n\n"
    "（3）识别记录与数据统计：保存识别历史，展示今日和累计识别次数；按今天、7天、14天、"
    "30天、90天等时间范围统计识别总量、分类分布、每日趋势和 Top10 物品排行。\n\n"
    "（4）系统设置与部署：支持深/浅主题切换、中英文界面、响应式布局和服务状态显示；"
    "采用 FastAPI + PyTorch + SQLite 架构，支持 Docker 部署。"
)

WORK = [
    "项目统筹与需求分析、系统架构设计\nFastAPI 识别/指南接口开发\n前后端联调及 Docker 部署",
    "AI 模型加载与图像推理实现\nMPS/CUDA/CPU 设备适配\n识别结果后处理\n构建 265 类标签与指南数据",
    "前端页面与交互实现\n拍照识别、图片上传、自动检测\n结果与指南展示、历史记录\n主题/语言切换及响应式布局",
    "SQLite 统计库与统计接口开发\n数据看板与图表展示\n系统测试、运行状态监测\n项目文档整理",
]

ROLES = ["组长", "组员", "组员", "组员"]

wb = load_workbook(SRC)
ws = wb.active
ws.title = "分组选题表"

# Remove example-specific data while keeping the layout and styles.
ws["A2"] = "第（ ）组"
ws["B2"] = TOPIC
ws["C2"] = FEATURES
for row in range(2, 6):
    ws.cell(row=row, column=4).value = None   # 学号
    ws.cell(row=row, column=5).value = None   # 姓名
    ws.cell(row=row, column=6).value = ROLES[row - 2]
    ws.cell(row=row, column=7).value = WORK[row - 2]
    ws.cell(row=row, column=8).value = 0.25
    ws.cell(row=row, column=8).number_format = "0.00%"
    ws.row_dimensions[row].height = 95

# A little more room for the nine-character topic and header.
ws.column_dimensions["A"].width = 16
ws.column_dimensions["B"].width = 30
ws.column_dimensions["G"].width = 40
# The example has an overlapping A:B column-width definition; split it so
# every column has an unambiguous width.
for col in "ABCDEFGH":
    dim = ws.column_dimensions[col]
    dim.min = dim.max = ord(col) - ord("A") + 1
ws.row_dimensions[1].height = 24

# Ensure the long merged feature cell and work cells wrap cleanly.
for row in range(2, 6):
    for col in (1, 2, 3, 6, 7):
        cell = ws.cell(row=row, column=col)
        existing = cell.alignment
        cell.alignment = Alignment(
            horizontal=existing.horizontal,
            vertical="center",
            wrap_text=True,
            text_rotation=existing.text_rotation,
            indent=existing.indent,
            shrink_to_fit=existing.shrink_to_fit,
            readingOrder=existing.readingOrder,
        )

# One-page landscape printing, convenient for a course form.
ws.page_setup.orientation = "landscape"
ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 1
ws.print_options.horizontalCentered = True

wb.properties.title = "垃圾识别分类小程序-分组选题表"
wb.properties.subject = "分组选题表"
wb.properties.creator = ""
wb.properties.lastModifiedBy = ""

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print(f"wrote {OUT}")
