# -*- coding: utf-8 -*-
"""Update the GreenEye course-design report to match the current code."""
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

HERE = Path(__file__).parent
BASE = HERE / "report_base.docx"
OUT = HERE / "report_new.docx"

doc = Document(BASE)
paras = doc.paragraphs

# Formatting templates copied from the existing report body.
TMPL_BODY = deepcopy(paras[66]._p)
TMPL_SUB = deepcopy(paras[71]._p)
TMPL_CAPTION = deepcopy(paras[74]._p)
TMPL_HEADING = deepcopy(paras[110]._p)


def set_para_text(p, text):
    """Replace a paragraph's content while keeping its paragraph and run formatting."""
    rpr = None
    for r in p.runs:
        if r._r.rPr is not None:
            rpr = deepcopy(r._r.rPr)
            break
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    r = p.add_run(text)
    if rpr is not None:
        r._r.insert(0, deepcopy(rpr))
    return p


def clone_para(template_el, text, keep_with_next=None):
    el = deepcopy(template_el)
    p = Paragraph(el, doc._body)
    set_para_text(p, text)
    if keep_with_next is not None:
        p.paragraph_format.keep_with_next = keep_with_next
    return p


def final_sectpr():
    return doc.element.body.find(qn("w:sectPr"))


def append_para(p):
    final_sectpr().addprevious(p._p)
    return p


def add_body(text):
    return append_para(clone_para(TMPL_BODY, text))


def add_sub(text):
    return append_para(clone_para(TMPL_SUB, text, keep_with_next=True))


def add_heading(text):
    return append_para(clone_para(TMPL_HEADING, text, keep_with_next=True))


def add_caption(text, for_table=False):
    p = clone_para(TMPL_CAPTION, text)
    p.paragraph_format.keep_with_next = bool(for_table)
    return append_para(p)


def add_picture(path, width_cm):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    pf.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    return p


# ── 1. Text updates in the existing sections 1–3 ───────────────────────────
set_para_text(paras[66],
    "在投放现场，用户往往能拍到物品，却未必知道适合检索的名称。为此，本项目以校园垃圾投放为应用场景，"
    "在 EcoVision 开源项目的基础上开展 GreenEye 垃圾分类识别系统的设计与开发。系统提供 Web 端和微信小程序"
    "两种入口：用户可拍照或从相册/本地选择图片，先核对系统识别出的物品名称，再根据垃圾类别和处理指南判断"
    "如何投放。对于由多种材料组成的物品，用户可分开拍摄，并结合现场分类标识核实建议。")

set_para_text(paras[72],
    "普通用户可以通过 Web 端或微信小程序拍照、选图或自动检测识别垃圾。AI 识别模型参与模型推理，"
    "为系统提供候选物品及其置信度。系统不设置账号和角色权限，普通用户是唯一的人类参与者。")

set_para_text(paras[76],
    "拍照识别。用户允许浏览器或微信小程序使用摄像头，将单件物品置于画面中央后提交当前画面。"
    "系统校验图片，调用模型推理，并显示物品名称、所属垃圾类别和置信度。若用户拒绝摄像头权限，"
    "可改用上传或相册选图。")

set_para_text(paras[78],
    "上传/相册识别。用户选择本地图片，或通过手机相册、系统拍照选图，系统读取、校验并执行 AI 图像识别。"
    "若文件损坏、无法读取或图片过大，应提示用户重新选择或先压缩，避免沿用上一次的结果。")

set_para_text(paras[80],
    "自动检测识别。用户开启自动检测后，系统在上一次请求完成后约 3 秒再次采集画面，逐次更新识别结果；"
    "关闭自动检测、切换页面、进入后台或发生错误时应停止采集。连续拍摄同一物品可能产生多条记录。")

set_para_text(paras[82],
    "查看处理指南。识别结果返回时，系统根据物品名称和类别查询处理指南；用户可查看分类知识、投放步骤"
    "及物品专属提示。微信小程序的指南页提供离线指南目录，可按物品名称搜索、按四类筛选并展开逐条建议；"
    "若没有专属提示，仍提供类别通用指南。Web 端切换语言后会重新获取本地化指南。")

set_para_text(paras[84],
    "查看识别记录。用户可在 Web 端识别页或小程序“我的”页查看本机历史，内容包含物品名称、类别、置信度"
    "与时间。服务端在首选结果置信度达到 5% 时写入识别日志，用于统计；本机历史只保留置信度达到 50% 的"
    "最近 50 条，未达到 50% 的候选结果仍可查看，但不写入本机历史。两端本地历史互不共享。")

set_para_text(paras[86],
    "查看数据统计。用户进入统计页，系统默认查询近 7 天数据，可切换今天、7/14/30/90 天并刷新。"
    "汇总指标、分类分布、每日趋势和物品排行随范围更新；Web 端显示识别总数、不同物品数、分类数、分类分布、"
    "每日趋势、Top 10 排行和分类统计；微信小程序显示识别次数、上榜物品数、垃圾类别数、分类占比环图、"
    "每日识别柱状和热门物品。排行由服务端按识别次数降序返回最多 20 项，Web 端展示前 10 项，"
    "小程序展示返回的上榜物品。")

set_para_text(paras[88],
    "切换主题。Web 端和小程序均可切换浅色/深色主题并保存到本机；小程序同时调整导航栏、背景和 tabBar "
    "配色，切换后保留当前识别结果与已选统计时段。")

set_para_text(paras[90],
    "切换语言。系统默认英文，可切换中文；切换后更新导航、按钮、提示、指南名称、投放建议和统计分类，"
    "保留当前识别结果与已选统计时段；服务端错误信息统一为英文。")

set_para_text(paras[92],
    "如图 3-2 所示，系统由识别与指南、记录与统计、系统管理三个功能域组成，Web 端与微信小程序共用同一套"
    "服务端能力。识别与指南回答“是什么、怎么投”，记录与统计用于回顾识别情况，系统管理提供界面设置、"
    "多端适配和运行状态提示。")

set_para_text(paras[96],
    "智能识别。Web 端的拍照识别、图片上传、自动检测和微信小程序的相机拍摄、相册/系统拍照、自动检测共用"
    "同一套 AI 识别流程。手动拍照只提交当前画面，上传/相册入口允许用户选取本地图片，自动检测在上一次请求"
    "完成后约 3 秒再次采集画面；关闭自动检测、切换页面或进入后台时停止后续采集。")

set_para_text(paras[97],
    "结果展示。系统对输入图片进行校验和解码，依据模型输出选择首选物品，展示名称、置信度和对应的垃圾类别；"
    "低置信度结果会显示“暂时无法确定”，同时列出可能候选。小程序显示类别图标、置信度进度条、推理耗时、"
    "其他可能及投放建议；Web 端显示类别徽标、置信度条、候选结果与指南面板。若画面中出现多个物品，"
    "用户可将目标物品单独置于画面中重新识别。")

set_para_text(paras[98],
    "处理指南。分类知识介绍该类别的判断依据，投放提示说明投放前的通用处理步骤，物品提示补充具体物品的"
    "注意事项；微信小程序指南页支持离线搜索和四类筛选。系统根据识别结果自动匹配指南，切换语言后重新获取"
    "本地化内容；若没有专属提示，仍返回类别通用指南。")

set_para_text(paras[99],
    "验收时可分别使用 Web 端和微信小程序对同一物品拍照或选图，检查两种入口是否均显示完整结果；"
    "再连续识别两种不同类别的物品，核对指南是否随识别结果变化。可在小程序指南页搜索物品名称并按类别筛选，"
    "确认离线指南可用。")

set_para_text(paras[101],
    "识别记录。服务端在首选结果置信度达到 5% 时将识别记录写入 SQLite，用于统计汇总；Web 端和小程序在本机"
    "保存置信度达到 50% 的最近 50 条历史，用于逐条回查。两端本地历史互不共享。今日计数按当天服务端记录"
    "汇总，近 365 天计数覆盖近 365 天的记录。")

set_para_text(paras[102],
    "数据统计。用户可选择今天、近 7 天、近 14 天、近 30 天或近 90 天。服务端返回识别总数、不同物品数、"
    "平均置信度、分类分布、每日趋势和最多 20 项的物品排行；Web 端显示识别总数、不同物品数、分类数、"
    "分类分布、每日趋势、Top 10 排行和分类统计，小程序显示识别次数、上榜物品数、垃圾类别数、分类占比环图、"
    "每日识别柱状和热门物品。各类别次数之和应等于同一时段的记录总数。")

set_para_text(paras[103],
    "物品排行按识别次数降序排列，由服务端从完整记录集聚合后返回最多 20 项，Web 端截取前 10 项展示，"
    "微信小程序展示服务端返回的上榜物品；若只有 6 种物品，则只显示 6 项。统计应在完整记录集上计算，"
    "不能只用排行中的物品计算分类占比。")

set_para_text(paras[105],
    "系统设置包括主题切换、中英双语、多端适配和运行状态。Web 端通过 CSS 变量和媒体查询实现三档断点的"
    "响应式布局；微信小程序采用原生四页 tabBar、相机组件和 Canvas 绘制统计图形，无需横向滚动即可查看主要"
    "内容。用户可切换显示主题与界面语言，选择保存在本机。")

set_para_text(paras[106],
    "运行状态应反映服务连接和模型加载情况。微信小程序页头以连接中/模型就绪/模型未就绪/连接失败等状态提示"
    "用户；Web 端首页和统计页也检查健康接口。即使页面可以打开，模型仍可能处于加载阶段，此时应提示用户等待，"
    "避免反复提交图片。")

set_para_text(paras[109],
    "系统基于 GreenEye 的 FastAPI 后端、PyTorch 模型、SQLite 存储和原生前端实现，通过 Docker 在本地部署；"
    "Web 端和微信小程序复用同一服务。若使用现有电脑和摄像头，可省去云主机租赁费用；主要投入为模型下载、"
    "环境配置和样本测试。演示前需验证离线重启、数据卷持久化、微信小程序真机连接及本机推理速度。")

# Captions and the two diagrams in section 3.
set_para_text(paras[74], "图 3-1\u3000GreenEye 系统用例图")
set_para_text(paras[94], "图 3-2\u3000GreenEye 系统功能结构图")

for p_index, img_name, width in [(73, "usecase_v3.png", 12.0), (93, "framework_v3.png", 14.47)]:
    p = paras[p_index]
    p.clear()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(HERE / img_name), width=Cm(width))

# ── 2. Section 2: role table ───────────────────────────────────────────────
# The user's group table image is the source of truth for names, IDs, roles,
# work packages and contribution values.
set_para_text(paras[69], "小组共四人，各成员角色、工作内容及贡献度如下：")

GROUP_ROWS = [
    ["学号", "姓名", "角色", "工作", "贡献度（%）"],
    ["2422441049", "李京儒", "组长",
     "项目统筹与需求分析、系统架构设计\nFastAPI 识别/指南接口开发\n前后端联调及 Docker 部署", "25.00%"],
    ["2422441046", "荣奕澄", "组员",
     "AI 模型加载与图像推理实现\nMPS/CUDA/CPU 设备适配\n识别结果后处理\n构建 265 类标签与指南数据", "25.00%"],
    ["2422441050", "张铮岩", "组员",
     "前端页面与交互实现\n拍照识别、图片上传、自动检测\n结果与指南展示、历史记录\n主题/语言切换及响应式布局", "25.00%"],
    ["2422441048", "叶涛豪", "组员",
     "SQLite 统计库与统计接口开发\n数据看板与图表展示\n系统测试、运行状态监测\n项目文档整理", "25.00%"],
]


def set_run_font(run, size=10.5, bold=False, font_name="宋体"):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), font_name)
    rfonts.set(qn("w:ascii"), font_name)
    rfonts.set(qn("w:hAnsi"), font_name)


def fill_cell(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5):
    for extra in list(cell.paragraphs[1:]):
        extra._p.getparent().remove(extra._p)
    p = cell.paragraphs[0]
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, size, bold)
        if i < len(lines) - 1:
            run.add_break()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.insert_element_before(
        borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
        "w:tblCaption", "w:tblDescription"
    )


def add_table(data, widths, header=True, font_size=10.5, left_cols=()):
    table = doc.add_table(rows=len(data), cols=len(widths))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is not None:
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(int(sum(widths) * 567)))
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.insert_element_before(
        layout, "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"
    )
    for ci, width in enumerate(widths):
        table.columns[ci].width = Cm(width)
    for ri, row in enumerate(data):
        trPr = table.rows[ri]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if header and ri == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for ci, value in enumerate(row):
            cell = table.cell(ri, ci)
            cell.width = Cm(widths[ci])
            align = WD_ALIGN_PARAGRAPH.LEFT if (ci in left_cols and ri > 0) else WD_ALIGN_PARAGRAPH.CENTER
            fill_cell(cell, value, bold=(header and ri == 0), align=align, size=font_size)
    return table


# Insert the group table after the lead-in, with a table caption and a short note.
GROUP_WIDTHS = [2.50, 1.55, 1.15, 7.45, 1.85]
group_table = add_table(GROUP_ROWS, GROUP_WIDTHS, left_cols=(3,))
caption = clone_para(TMPL_CAPTION, "表 2-1\u3000项目组成员角色、工作及贡献度", keep_with_next=True)
closing = clone_para(TMPL_BODY,
    "以上分工为暂定安排，全组共同参与需求评审、集成测试、原型演示和答辩。")
paras[69]._p.addnext(caption._p)
caption._p.addnext(group_table._tbl)
group_table._tbl.addnext(closing._p)

# ── 3. Remove the old empty sections 4–15 (coding and below are not required) ──
start_p = next(
    p for p in doc.paragraphs
    if p.style is not None and p.style.name == "Heading 3"
    and p.text.strip() == "项目版本及里程碑计划"
)
body = doc.element.body
children = list(body)
start_idx = children.index(start_p._p)
for child in children[start_idx:]:
    if child.tag == qn("w:sectPr"):
        continue
    body.remove(child)

# ── 4. New sections 4–9 ────────────────────────────────────────────────────

# 4. 项目版本及里程碑计划
add_heading("项目版本及里程碑计划")
add_body("项目于 2026 年 12 月 15 日启动，按课程安排推进，前期以需求、设计和原型为主。小组共 4 人，"
         "计划每人投入约 60 小时，贡献度各为 25%。项目按 15 个课程日编排，暂按工作日上午 8—12 时安排，"
         "周末及元旦当天不排课，实际课时以课程安排为准。")
add_sub("4.1 项目组织与分工")
add_body("项目实行组长负责制。李京儒负责项目统筹、需求分析、系统架构设计、FastAPI 识别/指南接口开发、"
         "前后端联调及 Docker 部署；荣奕澄负责 AI 模型加载与图像推理实现、MPS/CUDA/CPU 设备适配、"
         "识别结果后处理及 265 类标签与指南数据构建；张铮岩负责 Web 端与微信小程序页面和交互实现，"
         "包括拍照/上传/自动检测、结果与指南展示、历史记录、主题/语言切换及响应式布局；叶涛豪负责 SQLite "
         "统计库与统计接口开发、数据看板与图表展示、系统测试、运行状态监测及项目文档整理。"
         "全组共同参与需求评审、集成测试、原型演示和答辩。")
add_body("截至 2026 年 12 月 22 日，项目已完成后端 DDD 重构、Web 端和微信小程序四页（识别、指南、统计、我的）"
         "的主体功能，并优化了小程序界面和交互动效、修复首次启动自动识别问题。前端页面是本次版本更新的重点，"
         "Web 端和小程序复用同一套 FastAPI 服务、分类模型与统计库。")
add_sub("4.2 版本与验收节点")
add_body("项目采用版本化迭代推进。根据课程最新要求，2026 年 12 月 23 日进行原型演示，并提交课程设计报告"
         "（第 1—9 章）和页面设计（原型设计）；后续版本继续完成编码、测试与最终答辩。主要版本节点如表 4-1 所示。")
add_caption("表 4-1\u3000项目版本与里程碑计划", for_table=True)
add_table([
    ["版本 / 节点", "时间", "主要交付物与验收内容"],
    ["V0.1 需求与计划", "2026-12-15—12-16", "选题确认；需求分析；用例图、功能结构图；项目计划"],
    ["V0.2 设计评审", "2026-12-17—12-18", "总体架构、数据库设计、组件设计、数据流图、页面原型"],
    ["V0.5 多端原型", "2026-12-19—12-22", "DDD 后端、Web 端与微信小程序四页界面；识别、指南、统计数据联调"],
    ["阶段检查", "2026-12-23", "原型演示；提交课程设计报告（第 1—9 章）与页面设计（原型设计）"],
    ["V0.8 集成版本", "2026-12-24", "识别、指南、统计、历史记录完整联调；缺陷修复"],
    ["V1.0 演示答辩", "2026-12-28", "完成编码、测试与演示答辩"],
    ["V1.1 最终提交", "2027-01-05", "修订报告；整理源码、截图、测试与部署材料"],
], [3.2, 4.0, 7.4], left_cols=(2,))
add_sub("4.3 进度控制与风险应对")
add_body("各阶段以可演示成果为检查点：需求阶段核对用例与功能结构，设计阶段核对架构、数据库、组件与数据流图，"
         "原型阶段核对 Web 端和微信小程序主要流程。代码使用 Git 管理，提交后由组长检查并完成前后端联调；"
         "接口变更先更新数据模型和字段约定，再同步 Web 端与小程序。")
add_body("主要风险包括模型首次加载耗时较长、不同设备的推理性能差异、前后端接口变更以及课程安排调整。"
         "应对措施是：启动时预热模型并缓存权重，按 MPS、CUDA、CPU 的顺序自动选择可用设备；固定接口版本并保留"
         "/api 兼容路径；通过容器化部署、SQLite WAL 和数据卷减少环境差异；每周同步进度，遇到课程安排调整时"
         "优先保证原型演示和阶段交付。")

# 5. 架构设计
add_heading("架构设计")
add_body("GreenEye 采用分层架构与领域驱动设计（DDD）思想。前端由 Web 端和微信原生小程序组成；后端以 FastAPI "
         "提供统一 REST 接口，按识别、知识、统计三个模块组织，使用 SQLite 持久化识别日志，指南与翻译数据以 "
         "JSON 文件维护。总体架构如图 5-1 所示。")
add_picture(HERE / "architecture_v3.png", 14.5)
add_caption("图 5-1\u3000GreenEye 系统总体架构")
add_sub("5.1 分层职责")
add_body("系统自顶向下分为表现层、接口层、应用层、领域与基础设施层、数据与模型层，各层职责如表 5-1 所示。"
         "应用服务通过 Protocol 依赖抽象接口，具体实现由 bootstrap.py 中的 Container 统一装配，"
         "使领域规则不依赖 FastAPI、PyTorch 或 SQLAlchemy 等框架细节。")
add_caption("表 5-1\u3000GreenEye 架构分层与职责", for_table=True)
add_table([
    ["层次", "主要组成", "职责"],
    ["表现层", "Web 端（识别页、统计页）；微信小程序（识别、指南、统计、我的）",
     "图像采集、结果与指南展示、统计可视化、本机历史、主题与语言"],
    ["接口层", "FastAPI 路由；/api/v1 与 /api；静态资源路由；统一异常处理",
     "请求解析与校验；语言/天数参数；统一错误响应；静态文件托管"],
    ["应用层", "RecognizeImage、Knowledge、Statistics",
     "组织识别流程；指南查询与本地化；统计汇总与导出"],
    ["领域层", "Confidence、Prediction、RecognitionRecord、WasteGuide、DateRange",
     "置信度规则、领域实体与值对象、统计时间范围"],
    ["基础设施与数据层", "ConvNeXtClassifier、SqlRecognitionRepository、JsonGuideRepository、SqlStatisticsReader、"
     "SQLAlchemy/Alembic；SQLite、JSON、模型权重", "模型推理、数据读写、数据库迁移、外部数据适配"],
], [2.5, 6.6, 5.5], left_cols=(1, 2))
add_sub("5.2 关键设计")
add_body("依赖倒置与组合根。RecognizeImage 只依赖 ImageClassifier、Knowledge 和 RecognitionRepository，"
         "Statistics 只依赖 StatisticsReader 和 Knowledge；ConvNeXtClassifier、SqlRecognitionRepository、"
         "JsonGuideRepository、SqlStatisticsReader 分别实现这些接口。bootstrap.py 的 Container 统一装配 "
         "Settings、数据库会话、分类器、指南仓库、识别服务和统计服务，main.py 的 create_app 负责创建应用、"
         "挂载路由与静态目录，并在 lifespan 中完成迁移、模型预热和资源释放。")
add_body("识别流程。请求先经过 Base64 或 multipart 解析和 Pydantic 校验，Base64 字符串和上传文件均限制 10 MiB；"
         "图片解码后限制 25MP，并执行 EXIF 方向校正。分类器用线程锁保护模型推理，返回 Top-5 候选并过滤低于 "
         "0.5% 的分数；首选标签用于查询双语指南和类别信息。置信度达到 5% 时尝试写入识别记录，写入失败只记录"
         "日志，不影响识别结果的返回。")
add_body("多端与国际化。Web 端和微信小程序都调用同一套 REST 接口；接口同时挂载在 /api/v1 和 /api，默认英文，"
         "通过 lang=zh 获取中文内容。模型标签保留中文原始键作为稳定标识，显示名称、类别和投放建议在读取时"
         "本地化，旧记录在英文界面下仍可正常显示并参与聚合。统一异常处理将图片错误、参数校验错误和未预期错误"
         "转换为结构一致的英文错误响应。")
add_body("部署与运行。FastAPI 同时提供页面和静态资源，模型在启动时加载并预热后常驻内存，推荐使用单个 uvicorn "
         "worker 以免重复占用模型内存。Docker Compose 将服务、SQLite 数据卷和 ModelScope 缓存目录组合起来，"
         "可选 Nginx 做 HTTPS 反向代理；数据库路径可通过 GREENEYE_DB 配置，SQLite 开启 WAL 与 "
         "synchronous=NORMAL。")

# 6. UI设计
add_heading("UI设计")
add_body("GreenEye 面向校园垃圾分类场景，前端包含 Web 端和微信原生小程序。UI 设计强调“拍摄—识别—查看建议”的"
         "主流程，同时兼顾统计回顾、指南查阅与多端一致性；页面以简洁的卡片、清晰的层级和明确的反馈状态呈现。")
add_sub("6.1 设计原则")
add_body("（1）任务优先：识别页第一屏放置图像采集、自动识别和结果反馈；指南、统计、历史等功能放到下一层，"
         "减少用户完成任务所需的操作步骤。")
add_body("（2）信息分层：结果卡先给类别、名称和置信度，再给其他可能和投放建议；统计页先给总览数字，"
         "再给图表和排行，让用户先看结论再看细节。")
add_body("（3）状态清晰：对连接中、模型就绪、离线、模型未就绪、识别中、加载失败、无数据等状态分别给出提示，"
         "并在识别中禁用重复操作；摄像头权限被拒绝、图片过大、读取失败等情况提供可恢复的入口。")
add_body("（4）多端适配：Web 端使用响应式双栏布局；微信小程序使用四页 tabBar 和原生相机、相册、Canvas，"
         "手机端一屏可完成拍摄、查看结果和切换页面。")
add_body("（5）双语与主题：系统默认英文，可切换中文；支持浅色/深色主题，主题与语言保存在本机，切换后保留"
         "当前识别结果和统计时段。")
add_sub("6.2 页面组成")
add_body("GreenEye 的页面组成如表 6-1 所示。Web 端顶部导航提供品牌、服务状态、语言、统计入口和主题切换；"
         "识别页左栏为摄像头预览和操作区，右栏为结果、指南、计数和历史。微信小程序采用识别、指南、统计、我的"
         "四个底部页签，页头固定品牌、语言和主题按钮。")
add_caption("表 6-1\u3000GreenEye 页面组成", for_table=True)
add_table([
    ["端 / 页面", "主要内容"],
    ["Web 识别页（/）", "顶部导航（品牌、状态、语言、统计入口、主题）；左栏摄像头/预览与拍照、上传、系统拍照、"
     "自动识别；右栏结果卡、投放指南、今日/近 365 天计数、历史记录"],
    ["Web 统计页（/stats）", "时间范围（今天、7、14、30、90 天）；刷新；汇总卡片；分类分布环图；每日趋势柱图；"
     "Top 10 排行；分类统计"],
    ["小程序 识别（Scan）", "状态与今日/近 365 天入口；相机预览或吉祥物启动页；拍照、选照片、系统拍照；"
     "自动识别开关；结果卡（名称、类别、置信度、其他可能、投放建议）；最近记录"],
    ["小程序 指南（Guide）", "搜索框；按可回收物、有害垃圾、厨余垃圾、其他垃圾筛选；指南列表；"
     "展开查看投放建议"],
    ["小程序 统计（Stats）", "时间范围与刷新；识别次数、上榜物品数、垃圾类别数；分类占比环图；"
     "每日识别柱状图；热门物品"],
    ["小程序 我的（Me）", "识别入口引导卡；本机历史数量与保存规则；历史记录列表"],
], [3.4, 11.2], left_cols=(1,))
add_sub("6.3 交互与视觉")
add_body("小程序以绿色为主色，浅色主题页面背景为 #f1f6f4，深色主题页面背景为 #0d1716；主要文字色为 #102c25，"
         "主色为 #047857，在线状态和选中态使用 #059669，卡片圆角约 14rpx，按钮圆角约 12rpx。图标采用 Lucide "
         "图标（见小程序 icons/LICENSE），启动页使用吉祥物插画；分类统计环图使用原生 Canvas 2D 绘制，"
         "每日趋势图可横向滚动。")
add_body("识别页的相机组件、相册/系统拍照、自动识别开关和重试按钮遵循同一状态机：识别中禁用按钮，完成后在"
         "上一次请求完成约 3 秒后继续排程；关闭自动识别、切换页面、进入后台或出现错误时停止采集。摄像头被拒绝时"
         "给出提示并提供打开设置入口；图片过大时先压缩，读取失败或连接失败时显示对应错误。")
add_body("指南页提供搜索框和四类筛选，列表项可展开查看逐条投放建议；统计页提供今天、7/14/30/90 天范围，"
         "展示识别次数、上榜物品数、垃圾类别数、分类占比环图、每日识别柱状图和热门物品；我的页展示引导卡、"
         "本机识别历史数量和“仅保留置信度达到 50% 的最近 50 条结果”的规则。")
add_sub("6.4 页面原型")
add_picture(HERE / "ui_miniprogram.png", 14.5)
add_caption("图 6-1\u3000GreenEye 微信小程序界面原型（浅色主题）")
add_body("图 6-1 为根据最新小程序代码绘制的四页界面原型，实际实现中界面默认英文、可切换中文，并支持浅色/深色"
         "主题。Web 端沿用相同的品牌色、卡片和双语风格，保留识别页和统计页两个主要页面；页面中的数值为示例。")

# 7. 数据库设计
add_heading("数据库设计")
add_body("GreenEye 使用 SQLite 作为服务端识别日志数据库。为保持轻量并兼容旧版 EcoVision 数据，数据库只包含"
         "识别记录表 recognition_log；指南与翻译数据保存在 JSON 文件中，本机历史保存在浏览器 localStorage "
         "或微信本地存储。")
add_sub("7.1 概念结构")
add_body("系统只有一个核心实体“识别记录”。每条记录由自增 id 标识，保存模型原始标签、物品显示名、垃圾类别、"
         "置信度、推理耗时和创建时间。识别记录通过 label 字段与模型标签、指南条目关联；指南和类别翻译保存在"
         "版本化的 JSON 数据中，不建立额外的关系表。")
add_sub("7.2 逻辑结构")
add_body("recognition_log 表结构如表 7-1 所示。")
add_caption("表 7-1\u3000recognition_log 表结构", for_table=True)
add_table([
    ["字段名", "类型", "约束", "说明"],
    ["id", "INTEGER", "PRIMARY KEY, AUTOINCREMENT", "自增主键"],
    ["label", "TEXT", "NOT NULL", "模型原始标签，如“可回收物-饮料瓶”"],
    ["display_name", "TEXT", "NOT NULL", "中文物品名，用于旧数据聚合与默认显示"],
    ["category", "TEXT", "NOT NULL", "垃圾类别（可回收物、有害垃圾、厨余垃圾、其他垃圾）"],
    ["confidence", "REAL", "NOT NULL", "置信度，范围 0–1"],
    ["inference_ms", "REAL", "NOT NULL, DEFAULT 0", "推理耗时（毫秒）"],
    ["created_at", "TEXT", "NOT NULL, DEFAULT datetime('now','localtime')", "本地创建时间"],
], [3.2, 2.0, 4.3, 5.1], left_cols=(1, 2, 3))
add_body("表上建立 idx_log_created 索引（created_at），用于按时间范围查询统计数据。SQLAlchemy 模型 Log 映射该表；"
         "数据库连接启用 PRAGMA synchronous=NORMAL，启动时执行 Alembic 迁移。迁移 001_recognition 在表不存在时"
         "创建表，并为旧数据库补充索引，不重写已有数据；该基线迁移不支持自动降级。")
add_sub("7.3 数据写入与统计口径")
add_body("服务端在首选结果置信度达到 5% 时将识别记录写入 recognition_log，用于统计汇总；Web 端和小程序只把"
         "置信度达到 50% 的最近 50 条结果保存为本机历史，两端本地历史互不共享。统计接口按天数范围汇总识别总数、"
         "不同物品数、平均置信度、分类分布、每日趋势和 Top 20 物品；Web 端显示前 10 项排行，小程序展示服务端"
         "返回的上榜物品。")
add_body("recognition_log 不包含用户 ID 或设备 ID，服务端统计对 Web 端和小程序的所有设备共享。类别和显示名的"
         "本地化在查询时通过指南/翻译数据完成，数据库保留中文原始键。导出接口最多返回 10,000 条记录，"
         "统计范围参数 days 限制在 1–365。")

# 8. 组件设计
add_heading("组件设计")
add_body("GreenEye 后端按照识别、知识、统计三个业务模块和共享基础设施组织，每个模块分为领域、应用、基础设施"
         "和接口四层；前端按 Web 端和微信小程序分别组织。组件划分与职责如下。")
add_sub("8.1 后端组件")
add_caption("表 8-1\u3000GreenEye 后端组件及职责", for_table=True)
add_table([
    ["模块", "关键组件", "主要职责"],
    ["Recognition 识别", "RecognizeImage、Confidence、Prediction、RecognitionRecord、ConvNeXtClassifier、"
     "SqlRecognitionRepository、路由", "校验图片；执行模型推理与 Top-5 过滤；匹配指南；返回结果并在置信度 "
     "≥5% 时写日志"],
    ["Knowledge 知识", "Knowledge、WasteGuide、JsonGuideRepository、路由",
     "加载 265 类双语指南；指南查询、搜索、分类与名称/类别本地化"],
    ["Statistics 统计", "Statistics、DateRange、SqlStatisticsReader、路由",
     "按天数汇总识别总数、不同物品数、平均置信度、分类分布、每日趋势、Top 20 物品；导出"],
    ["Shared / Bootstrap", "Settings、Container、Log、database/migrate、Services、Language、create_app",
     "配置、依赖注入、数据库会话与迁移、统一异常处理、应用装配"],
], [2.6, 6.2, 5.8], left_cols=(2,))
add_body("应用服务通过 Python Protocol 依赖抽象：RecognizeImage 依赖 ImageClassifier、Knowledge 和 "
         "RecognitionRepository；Statistics 依赖 StatisticsReader 和 Knowledge。具体实现由 bootstrap 中的 "
         "Container 统一注入，便于使用固定模型输出进行测试以及替换数据源。")
add_sub("8.2 前端组件")
add_body("Web 端组件包括 index.html（识别页）、app.js（摄像头、上传、自动识别、结果与历史逻辑）、stats.html"
         "（统计页）、names.js（物品名称本地化）和 style.css（主题与响应式样式）。微信小程序采用原生组件，"
         "app.json 配置四个页面与 tabBar；header.wxml 和 history.wxml 为公共模板；pages 目录下分别是识别、指南、"
         "统计、我的四个页面；utils 目录包含 api.js（请求封装）、ui.js（双语与主题）、localize.js（结果本地化）"
         "和 catalog.js（离线指南目录）。")
add_body("Web 端和小程序都通过 REST 接口访问同一后端，但各自维护本机历史；Web 端使用浏览器 localStorage，"
         "小程序使用 wx.setStorageSync。两端都支持中英文切换与深浅主题，并保留当前识别结果或统计时段。")
add_sub("8.3 主要接口")
add_caption("表 8-2\u3000GreenEye 主要接口", for_table=True)
add_table([
    ["方法", "路径（/api/v1，兼容 /api）", "用途"],
    ["POST", "/predict", "提交 Base64 JSON 图片，返回识别结果、指南和候选"],
    ["POST", "/predict/upload", "以 multipart/form-data 上传图片文件"],
    ["GET", "/labels", "返回 265 个模型标签"],
    ["GET", "/categories?lang=en|zh", "返回垃圾类别及颜色/图标"],
    ["GET", "/guides、/guides/search、/guides/{label}", "指南查询、搜索和获取，支持 lang 参数"],
    ["GET", "/stats?days=7", "按天数范围返回统计汇总"],
    ["GET", "/stats/export?days=7", "导出明细记录，最多 10,000 条"],
    ["GET", "/health", "健康检查：模型加载、设备、指南数、数据库大小"],
    ["GET", "/、/stats、/static/*", "Web 页面与静态资源（不在 /api 前缀下）"],
], [1.6, 5.4, 7.6], left_cols=(1, 2))
add_body("识别请求的 JSON 字段 image 的 Base64 字符串最大 10 MiB，multipart 文件同样限制 10 MiB，解码后图片"
         "不超过 25MP；lang 默认 en，days 范围 1–365。接口同时挂载在 /api/v1 和 /api，便于旧版 Web 端平滑升级。"
         "统一异常处理将 InvalidImage 转换为 400、参数校验错误转换为 422、未预期异常转换为 500，错误信息统一为英文。")

# 9. 数据流图
add_heading("数据流图")
add_body("系统数据流图按顶层图（Level 0）和一层图（Level 1）描述。顶层图把 GreenEye 视为一个加工，一层图将"
         "其分解为图像识别与结果、指南查询与本地化、统计汇总与导出三个加工。")
add_sub("9.1 顶层数据流图")
add_picture(HERE / "dfd_top.png", 14.5)
add_caption("图 9-1\u3000GreenEye 顶层数据流图")
add_body("顶层图的外部实体为普通用户和 AI 识别模型。普通用户通过 Web 端或微信小程序提交图片、语言参数和"
         "统计天数，系统返回识别结果、处理指南和统计数据；AI 识别模型接收待识别图像并返回候选标签与置信度。")
add_sub("9.2 一层数据流图")
add_picture(HERE / "dfd_level1.png", 14.5)
add_caption("图 9-2\u3000GreenEye 一层数据流图")
add_body("一层图中，P1 接收用户图片并调用 AI 识别模型，结合指南数据生成识别结果；置信度达到 5% 时向 D1 "
         "写入识别记录。P2 从 D2 读取 guides.json 与 translations.json，为识别结果提供名称、类别和投放指南；"
         "P3 从 D1 读取识别记录，并借助 D2 中的类别/名称翻译，返回统计汇总与导出数据。")
add_body("识别日志的写入阈值为 5%，本机历史只在置信度达到 50% 时写入客户端存储，最多保留最近 50 条；"
         "本机历史属于客户端数据存储，不参与服务端统计。统计口径与第 7 章一致：服务端在首选结果置信度达到 "
         "5% 时记录，Web 端和小程序各自保存本机历史，统计页按选定天数汇总所有设备的服务端记录。")

doc.save(OUT)
print("saved", OUT)
