# -*- coding: utf-8 -*-
"""把第 4—9 章写入课程设计报告（在已完成的第 1—3 章之后追加，不改动既有内容）。"""
import shutil
from pathlib import Path

from docx import Document

from docx_helpers import Builder

HERE = Path(__file__).parent
BASE_GROUP = Path(r"F:/LessonFiles/2027Spring/RubbishingBin/Waste-Classification/.workbuddy/report_current.docx")
OUT = HERE / "Green Eye_课程设计报告（更新版）.docx"

shutil.copyfile(BASE_GROUP, OUT)
doc = Document(str(OUT))
b = Builder(doc)

# 找到“项目版本及里程碑计划”及其后的全部空标题（编码及之后为老师不要求的内容占位）
paras = doc.paragraphs
start_idx = next(i for i, p in enumerate(paras)
                 if p.style is not None and p.style.name == "Heading 3"
                 and p.text.strip() == "项目版本及里程碑计划")
end_idx = next(i for i, p in enumerate(paras)
               if p.style is not None and p.style.name == "Heading 3"
               and p.text.strip() == "编码")
print("replace paras", start_idx, "→", end_idx - 1)

# 第 3 章的图（用例图、功能结构图）在模板里仍是旧版，用新图替换图片内容（保留段落位置与图题）。
from docx.oxml.ns import qn

def replace_picture(p, image_path, max_width_cm=14.5):
    """替换段落中 inline 图片的二进制内容，并按新图宽高比更新显示尺寸。"""
    from docx.shared import Emu
    blips = p._p.findall(".//" + qn("a:blip"))
    if not blips:
        return False
    rId = blips[0].get(qn("r:embed"))
    part = doc.part.related_parts[rId]
    new_bytes = Path(image_path).read_bytes()
    # 读取 PNG 宽高
    import struct
    if new_bytes[:4] == b"\xff\xd8":
        # JPEG: 解析 SOF
        i = 2; w = h = 0
        while i < len(new_bytes):
            if new_bytes[i] != 0xFF: break
            marker = new_bytes[i+1]
            if marker in (0xC0,0xC1,0xC2):
                h, w = struct.unpack(">HH", new_bytes[i+5:i+9]); break
            i += 2 + struct.unpack(">H", new_bytes[i+2:i+4])[0]
    else:
        w, h = struct.unpack(">II", new_bytes[16:24])
    part._blob = new_bytes
    cx = int(max_width_cm * 360000)
    cy = int(cx * h / w)
    for inl in p._p.xpath(".//wp:inline"):
        ext = inl.xpath("./wp:extent")
        if ext:
            ext[0].set("cx", str(cx)); ext[0].set("cy", str(cy))
        for e2 in inl.xpath(".//a:xfrm/a:ext"):
            e2.set("cx", str(cx)); e2.set("cy", str(cy))
        for e3 in inl.xpath("./wp:docPr"):
            e3.set("descr", Path(image_path).name)
    return True

# 图 3-1 用例图（P73 图片段）与 图 3-2 功能结构图（P93）——仅替换图片数据，不改文字
for idx, new_img in ((73, HERE / "usecase_v3.png"), (93, HERE / "framework_v4_embed.png")):
    p = paras[idx]
    if replace_picture(p, new_img):
        print("replaced picture at", idx)

# 删除从 start_idx 到 end_idx-1 的占位标题（项目版本…到 数据流图 等空标题，以及“编码”前的占位）
body = doc.element.body
to_remove = [p._p for p in paras[start_idx:end_idx]]
# 占位章节之间可能夹有表格（例如表 4-1 的旧占位），一并移除
children = list(body)
idxs = [children.index(el) for el in to_remove if el in children]
if idxs:
    lo, hi = min(idxs), max(idxs)
    for el in children[lo:hi + 1]:
        if el.tag == qn("w:tbl"):
            to_remove.append(el)
for el in to_remove:
    if el.getparent() is not None:
        el.getparent().remove(el)

# ──────────────────────────────────────────────
# 4 项目版本及里程碑计划
# ──────────────────────────────────────────────
b.heading("项目版本及里程碑计划")
b.body("项目于 2026 年 12 月 15 日启动，按课程安排推进，前期以需求、设计和原型为主。小组共 4 人，计划每人投入约 25% 的工作量，"
       "采用版本化迭代方式推进：先保证识别主链路可运行，再补齐指南、统计、双语与主题，最后完成微信小程序和部署交付。")

b.sub("4.1 项目组织与分工")
b.body("项目实行组长负责制。李京儒负责项目统筹、需求分析、系统架构设计、FastAPI 识别/指南接口开发、前后端联调及 Docker 部署；"
       "荣奕澄负责 AI 模型加载与图像推理、MPS/CUDA/CPU 设备适配、识别结果后处理以及 265 类标签与指南数据构建；"
       "叶涛豪负责 SQLite 统计库与统计接口、数据看板与图表、系统测试与运行状态监测、项目文档；"
       "张铮岩负责前端页面与交互，包括拍照识别、图片上传、自动检测、结果与指南展示、历史记录、主题/语言切换及响应式布局。")
b.body("截至 2026 年 12 月 22 日，项目已完成后端 DDD 重构、Web 端和微信小程序四页（识别、指南、统计、我的）开发、"
       "265 类中英双语指南数据整理、算法与接口测试脚本，以及 Docker Compose 部署配置。")

b.sub("4.2 版本与验收节点")
b.body("项目采用版本化迭代推进。根据课程最新要求，2026 年 12 月 23 日进行原型演示，并提交课程设计报告（第 1—9 章）与页面设计（原型设计）；"
       "后续按课程安排推进测试、部署与答辩。各版本的里程碑与交付物如表 4-1 所示。")
b.caption("表 4-1\u3000项目版本与里程碑计划", for_table=True)
b.append_table(b.table([
    ["版本/节点", "时间", "主要内容", "交付物"],
    ["V0.1 需求与分析", "12 月 15 日—12 月 17 日", "确定选题与场景，完成用例分析、功能结构与系统分析", "需求分析、系统分析报告"],
    ["V0.5 后端骨架", "12 月 17 日—12 月 19 日", "FastAPI 识别/指南/统计接口、DDD 分层、SQLite 迁移、模型加载与推理", "可调用的后端接口、单元测试"],
    ["V1.0 Web 端", "12 月 19 日—12 月 21 日", "识别页、统计页、双语、深浅主题、响应式布局", "Web 端可演示版本"],
    ["V1.5 微信小程序", "12 月 21 日—12 月 22 日", "四页 tabBar、原生相机/相册/Canvas 图表、本机历史", "小程序可预览版本"],
    ["V2.0 原型演示", "12 月 23 日", "完成原型演示；提交课程设计报告与页面设计", "课程设计报告（第 1—9 章）、原型演示"],
    ["V2.1 测试与部署", "12 月 23 日—12 月 26 日", "单元测试、接口测试、Docker 部署与运行状态检查", "测试记录、部署说明"],
    ["V3.0 答辩", "按课程安排", "整理演示脚本与答辩材料，完成最终验收", "演示材料、最终报告"],
], [2.6, 3.0, 6.2, 4.0], left_cols=(2, 3)))

b.sub("4.3 进度控制与风险应对")
b.body("各阶段以可演示成果为检查点：需求阶段核对用例与功能结构，设计阶段核对架构、数据库、组件与数据流图，原型阶段核对 Web 端与小程序的页面和交互。"
       "每个检查点由全组共同评审，发现偏差在下一阶段初修正。")
b.body("主要风险包括模型首次加载耗时较长、不同设备的推理性能差异、前后端接口变更以及课程安排调整。应对措施是：启动时预热模型并缓存，"
       "接口同时挂载 /api/v1 与 /api 以兼容旧版 Web 端，接口参数和返回字段通过 Pydantic 模型约束，并通过自动化测试尽早发现问题。")

# ──────────────────────────────────────────────
# 5 架构设计
# ──────────────────────────────────────────────
b.heading("架构设计")
b.body("GreenEye 采用分层架构与领域驱动设计（DDD）思想。前端由 Web 端和微信原生小程序组成；后端以 FastAPI 为接口框架，"
       "按 recognition（识别）、knowledge（知识）、statistics（统计）三个业务模块和 shared（共享基础设施）组织；"
       "数据存储使用 SQLite，模型使用 ModelScope 上的 ConvNeXt-Base 图像分类模型。系统总体架构如图 5-1 所示。")
b.picture(HERE / "architecture_v5.png", 14.8)
b.caption("图 5-1\u3000GreenEye 系统总体架构")

b.sub("5.1 分层职责")
b.body("系统自顶向下分为表现层、接口层、应用层、领域模型层、基础设施与数据层。各层职责如表 5-1 所示。应用服务通过 Python Protocol 依赖抽象，"
       "接口层只负责参数校验与响应组装，具体实现由组合根 Container 统一注入。")
b.caption("表 5-1\u3000GreenEye 架构分层与职责", for_table=True)
b.append_table(b.table([
    ["层次", "主要组成", "职责"],
    ["表现层", "Web 端（index.html、app.js、stats.html、style.css）；微信小程序四页（index、guide、stats、mine）及工具模块",
     "采集图片、提交识别请求、渲染结果与指南、展示本机历史与统计图表；处理主题、语言与交互状态"],
    ["接口层", "FastAPI 路由：/api/predict、/api/predict/upload、/api/guides、/api/categories、/api/labels、/api/stats、/api/stats/export、/api/health",
     "REST/JSON 接口，Base64 与 multipart 入参校验（10 MiB 上限），统一异常处理（400/422/500）"],
    ["应用层", "RecognizeImage（识别用例）、Knowledge（指南检索与本地化）、Statistics（统计汇总与导出）、Container（组合根）",
     "编排业务流程：推理→查指南→写记录；指南查询与翻译；按日期范围汇总与导出"],
    ["领域模型层", "Confidence、Prediction、RecognitionRecord、WasteGuide、DateRange",
     "定义置信度阈值（≥50% 识别、≥5% 可记录）、记录实体、指南值与时间范围边界"],
    ["基础设施与数据层", "ConvNeXtClassifier、JsonGuideRepository、SqlRecognitionRepository、SqlStatisticsReader、database/Alembic、Settings",
     "模型加载与推理，JSON 指南与翻译，SQLite 读写与统计查询，配置与迁移"],
], [2.6, 6.4, 6.8], left_cols=(0, 1, 2)))

b.sub("5.2 关键设计")
b.body("依赖倒置与组合根。RecognizeImage 只依赖 ImageClassifier、Knowledge 和 RecognitionRepository 三个接口；Statistics 只依赖 StatisticsReader 和 Knowledge。"
       "具体实现（ConvNeXtClassifier、JsonGuideRepository、SqlRecognitionRepository、SqlStatisticsReader）在 bootstrap.Container 中装配并注入，便于用固定模型输出进行测试以及替换数据源。")
b.body("识别流程。请求先经过 Base64 或 multipart 解析和 Pydantic 校验；Base64 字符串和上传文件均限制 10 MiB，解码后图片不超过 25MP。"
       "模型返回 Top-5 候选，置信度低于 0.5% 的噪声被过滤；首选结果置信度达到 5% 时写入识别记录，达到 50% 时前端页面才显示为可信结果并计入本机历史。")
b.body("多端与国际化。Web 端和微信小程序都调用同一套 REST 接口；接口同时挂载在 /api/v1 和 /api，默认英文，可通过 lang 参数切换中文。"
       "指南名称、类别与提示由 translations.json 提供；统计接口返回的数据在查询时按语言本地化，数据库保留中文原始键，保证旧数据与新数据可一起聚合。")
b.body("部署与运行。FastAPI 同时提供页面和静态资源；模型在应用启动时加载并预热后常驻内存，推理在锁保护下串行执行；Docker Compose 将应用打包为单容器，"
       "识别日志通过数据卷持久化，部署结构如图 5-2 所示。")
b.picture(HERE / "deploy_v4_embed.png", 14.8)
b.caption("图 5-2\u3000GreenEye 部署图")

# ──────────────────────────────────────────────
# 6 UI 设计
# ──────────────────────────────────────────────
b.heading("UI设计")
b.body("GreenEye 面向校园垃圾分类场景，前端包含 Web 端和微信原生小程序。UI 设计围绕“拍摄—识别—查看建议”的主任务展开，"
       "整体采用绿色系配色，浅色主题页面背景为 #f1f6f4、主色为 #047857，深色主题背景为 #0d1716、主色为 #65e7b5，"
       "图标使用 Lucide 线性图标，状态与反馈以文字和颜色同时表达。")

b.sub("6.1 设计原则")
b.body("（1）任务优先：识别页第一屏放置图像采集、自动识别和结果反馈；指南、统计、历史等功能放到下一层标签页，减少用户完成任务所需的操作。")
b.body("（2）信息分层：结果卡先给类别、名称和置信度，再给其他可能和投放建议；统计页先给总览数字，再给图表和排行，让用户先看结论再看细节。")
b.body("（3）状态清晰：对连接中、模型就绪、离线、模型未就绪、识别中、加载失败、无数据等状态分别给出提示，并在识别中禁用重复操作；"
       "低置信度结果以“暂时无法确定”与候选列表呈现，避免误导。")
b.body("（4）多端适配：Web 端使用响应式双栏布局，窄屏时改为上下堆叠；微信小程序使用四页 tabBar 和原生相机、相册、Canvas，"
       "针对手机屏幕调整字号、间距与点击区域。")
b.body("（5）双语与主题：系统默认英文，可切换中文；支持浅色/深色主题，主题与语言保存在本机，切换后保留当前识别结果和统计时段。")

b.sub("6.2 页面组成")
b.body("GreenEye 的页面组成如表 6-1 所示。Web 端顶部导航提供品牌、服务状态、语言、统计入口和主题切换；识别页左侧为摄像头预览与操作按钮，右侧为结果、指南、"
       "今日/累计计数和历史记录；统计页提供时间范围选择、总览指标、分类分布环形图、每日趋势柱状图和物品排行。微信小程序以 tabBar 切换四个页面："
       "识别、指南、统计、我的。")
b.caption("表 6-1\u3000GreenEye 页面组成", for_table=True)
b.append_table(b.table([
    ["端口", "页面", "主要内容"],
    ["Web 端", "识别页（/）", "摄像头预览、拍照/上传/手机拍照按钮、自动识别开关、结果卡（类别、名称、置信度、其他可能）、处理指南、今日与近 365 天计数、历史记录"],
    ["Web 端", "统计页（/stats）", "今天/7/14/30/90 天范围、刷新、识别总数/不同物品数/分类数、分类分布环形图、每日趋势柱状图、Top 10 物品、分类统计"],
    ["小程序", "识别页 index", "启动页与相机取景、选照片/拍一张、自动识别开关、结果卡、候选结果、投放建议、四色垃圾桶入口、最近识别"],
    ["小程序", "指南页 guide", "物品名称搜索、全部/四类筛选、指南列表、点击展开投放建议"],
    ["小程序", "统计页 stats", "时间范围、日期区间、识别次数/上榜物品/垃圾类别、分类占比环图、每日识别柱图、热门物品排行"],
    ["小程序", "我的页 mine", "个人卡（这是什么垃圾？/拍摄识别）、本机识别历史与保留规则"],
], [1.6, 2.6, 11.6], left_cols=(1, 2)))

b.sub("6.3 交互与视觉")
b.body("小程序以绿色为主色，浅色主题下页面背景为 #f1f6f4，文字色为 #102c25，卡片为白色圆角；深色主题通过 CSS 变量整体切换，同时更新导航栏、背景和 tabBar 配色。"
       "识别页未开启相机时展示吉祥物与环绕轨道动画，开启后显示取景框四角、扫描光束和底部识别结果标签；识别中按钮禁用并显示扫描动画。")
b.body("识别页的相机组件、相册/系统拍照、自动识别开关和重试按钮遵循同一状态机：识别中禁用按钮，完成后在上一次请求完成约 3 秒后再触发自动识别；"
       "切页、进入后台或出错时停止自动识别。相机权限被拒绝时提示“请在设置中允许使用相机”，并提供打开设置或重试入口。")
b.body("指南页提供搜索框和四类筛选，列表项可展开查看逐条投放建议；统计页提供今天、7/14/30/90 天范围，展示识别次数、上榜物品、垃圾类别三个总览数字，"
       "以及使用原生 Canvas 2D 绘制的分类占比环图、可横向滚动的每日柱图和热门物品进度条；我的页展示本机历史，仅保留置信度达到 50% 的最近 50 条。")
b.body("Web 端保持同一套信息结构与配色，识别页双栏展示摄像头与结果；统计页使用 Chart.js 绘制环形图和柱状图，悬停显示次数和占比；"
       "顶部状态点以颜色区分“连接中/模型就绪/离线/模型未就绪”。")

b.sub("6.4 页面原型")
b.body("根据最新小程序代码绘制的四页界面原型如图 6-1 所示，展示浅色主题、中文界面下的识别、指南、统计、我的四个页面。"
       "实际运行中默认英文，可切换中文，并支持深浅主题切换；Web 端页面结构与小程序一致，但采用更宽的双栏布局。")
b.picture(HERE / "ui_final.png", 14.8)
b.caption("图 6-1\u3000GreenEye 微信小程序界面原型")

# ──────────────────────────────────────────────
# 7 数据库设计
# ──────────────────────────────────────────────
b.heading("数据库设计")
b.body("GreenEye 使用 SQLite 作为服务端识别日志数据库。为保持轻量并兼容旧版 EcoVision 数据，数据库只包含识别记录表 recognition_log；"
       "指南与翻译数据保存在 JSON 文件中，本机历史保存在浏览器 localStorage 或微信本地存储。数据库 E-R 关系如图 7-1 所示。")
b.picture(HERE / "er_v4_embed.png", 14.5)
b.caption("图 7-1\u3000GreenEye 数据库 E-R 图")

b.sub("7.1 概念结构")
b.body("系统只有一个核心实体“识别记录”。每条记录由自增 id 标识，保存模型原始标签、物品显示名、垃圾类别、置信度、推理耗时和创建时间。"
       "识别记录通过 label 字段与模型标签、指南条目关联；指南和类别翻译保存在版本化的 JSON 数据中，不建立额外的关系表。")
b.sub("7.2 逻辑结构")
b.body("recognition_log 表结构如表 7-1 所示。")
b.caption("表 7-1\u3000recognition_log 表结构", for_table=True)
b.append_table(b.table([
    ["字段名", "类型", "约束", "说明"],
    ["id", "INTEGER", "PRIMARY KEY, AUTOINCREMENT", "自增主键"],
    ["label", "TEXT", "NOT NULL", "模型原始标签，如“可回收物-饮料瓶”"],
    ["display_name", "TEXT", "NOT NULL", "中文物品名，用于旧数据聚合与默认显示"],
    ["category", "TEXT", "NOT NULL", "垃圾类别（可回收物、有害垃圾、厨余垃圾、其他垃圾）"],
    ["confidence", "REAL", "NOT NULL", "置信度，范围 0–1"],
    ["inference_ms", "REAL", "NOT NULL, DEFAULT 0", "推理耗时（毫秒）"],
    ["created_at", "TEXT", "NOT NULL, DEFAULT datetime('now','localtime')", "本地创建时间"],
], [3.2, 2.0, 4.3, 5.1], left_cols=(1, 2, 3)))
b.body("表上建立 idx_log_created 索引（created_at），用于按时间范围查询统计数据。SQLAlchemy 模型 Log 映射该表；"
       "数据库连接启用 PRAGMA synchronous=NORMAL，启动时执行 Alembic 迁移。迁移 001_recognition 在表不存在时创建表，并为旧数据库补充索引，"
       "不重写已有数据；该基线迁移不支持自动降级。")
b.sub("7.3 数据写入与统计口径")
b.body("服务端在首选结果置信度达到 5% 时将识别记录写入 recognition_log，用于统计汇总；Web 端和小程序只把置信度达到 50% 的最近 50 条结果保存为本机历史，"
       "两端本地历史互不共享。统计接口按天数范围汇总识别总数、不同物品数、平均置信度、分类分布、每日趋势和 Top 20 物品；"
       "Web 端显示前 10 项排行，小程序展示服务端返回的上榜物品。")
b.body("recognition_log 不包含用户 ID 或设备 ID，服务端统计对 Web 端和小程序的所有设备共享。类别和显示名的本地化在查询时通过指南/翻译数据完成，"
       "数据库保留中文原始键。导出接口最多返回 10,000 条记录，统计范围参数 days 限制在 1–365。")

# ──────────────────────────────────────────────
# 8 组件设计
# ──────────────────────────────────────────────
b.heading("组件设计")
b.body("GreenEye 后端按照识别、知识、统计三个业务模块和共享基础设施组织，每个模块分为领域、应用、基础设施和接口四层；前端按 Web 端和微信小程序分别组织。"
       "后端组件及其依赖关系如图 8-1 所示。")
b.picture(HERE / "components_v4_embed.png", 14.8)
b.caption("图 8-1\u3000GreenEye 后端组件图")
b.sub("8.1 后端组件")
b.caption("表 8-1\u3000GreenEye 后端组件及职责", for_table=True)
b.append_table(b.table([
    ["模块", "关键组件", "主要职责"],
    ["Recognition 识别", "RecognizeImage、Confidence、Prediction、RecognitionRecord、ConvNeXtClassifier、SqlRecognitionRepository、路由",
     "校验图片；执行模型推理与 Top-5 过滤；匹配指南；返回结果并在置信度 ≥5% 时写日志"],
    ["Knowledge 知识", "Knowledge、WasteGuide、JsonGuideRepository、路由",
     "加载 265 类双语指南；指南查询、搜索、分类与名称/类别本地化"],
    ["Statistics 统计", "Statistics、DateRange、SqlStatisticsReader、路由",
     "按天数汇总识别总数、不同物品数、平均置信度、分类分布、每日趋势、Top 20 物品；导出"],
    ["Shared / Bootstrap", "Settings、Container、Log、database/migrate、Services、Language、create_app",
     "配置、依赖注入、数据库会话与迁移、统一异常处理、应用装配"],
], [2.6, 6.2, 5.8], left_cols=(2,)))
b.body("应用服务通过 Python Protocol 依赖抽象：RecognizeImage 依赖 ImageClassifier、Knowledge 和 RecognitionRepository；Statistics 依赖 StatisticsReader 和 Knowledge。"
       "具体实现由 bootstrap 中的 Container 统一注入，便于使用固定模型输出进行测试以及替换数据源。")
b.sub("8.2 前端组件")
b.body("Web 端组件包括 index.html（识别页）、app.js（摄像头、上传、自动识别、结果与历史逻辑）、stats.html（统计页）、names.js（物品名称本地化）和 style.css（主题与响应式样式）。"
       "微信小程序采用原生组件，app.json 配置四个页面与 tabBar；header.wxml 和 history.wxml 为公共模板；pages 目录下分别是识别、指南、统计、我的四个页面；"
       "utils 目录包含 api.js（请求封装）、ui.js（双语与主题）、localize.js（结果本地化）和 catalog.js（离线指南目录）。")
b.body("Web 端和小程序都通过 REST 接口访问同一后端，但各自维护本机历史；Web 端使用浏览器 localStorage，小程序使用 wx.setStorageSync。"
       "两端都支持中英文切换与深浅主题，并保留当前识别结果或统计时段。")
b.sub("8.3 主要接口")
b.caption("表 8-2\u3000GreenEye 主要接口", for_table=True)
b.append_table(b.table([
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
], [1.6, 5.4, 7.6], left_cols=(1, 2)))
b.body("识别请求的 JSON 字段 image 的 Base64 字符串最大 10 MiB，multipart 文件同样限制 10 MiB，解码后图片不超过 25MP；lang 默认 en，days 范围 1–365。"
       "接口同时挂载在 /api/v1 和 /api，便于旧版 Web 端平滑升级。统一异常处理将 InvalidImage 转换为 400、参数校验错误转换为 422、未预期异常转换为 500，错误信息统一为英文。")

# ──────────────────────────────────────────────
# 9 数据流图
# ──────────────────────────────────────────────
b.heading("数据流图")
b.body("系统数据流图按顶层图（Level 0）和一层图（Level 1）描述。顶层图把 GreenEye 视为一个加工，一层图将其分解为图像识别与结果、指南查询与本地化、"
       "统计汇总与导出三个加工。")
b.sub("9.1 顶层数据流图")
b.picture(HERE / "dfd_top_v4_embed.png", 14.5)
b.caption("图 9-1\u3000GreenEye 顶层数据流图")
b.body("顶层图的外部实体为普通用户和 AI 识别模型。普通用户通过 Web 端或微信小程序提交图片、语言参数和统计天数，系统返回识别结果、处理指南和统计数据；"
       "AI 识别模型接收待识别图像并返回候选标签与置信度。")
b.sub("9.2 一层数据流图")
b.picture(HERE / "dfd_level1_v4_embed.png", 14.8)
b.caption("图 9-2\u3000GreenEye 一层数据流图")
b.body("一层图中，P1 接收用户图片并调用 AI 识别模型，结合指南数据生成识别结果；置信度达到 5% 时向 D1 写入识别记录。"
       "P2 从 D2 读取 guides.json 与 translations.json，为识别结果提供名称、类别和投放指南；P3 从 D1 读取识别记录，并借助 D2 中的类别/名称翻译，返回统计汇总与导出数据。")
b.body("识别日志的写入阈值为 5%，本机历史只在置信度达到 50% 时写入客户端存储，最多保留最近 50 条；本机历史属于客户端数据存储，不参与服务端统计。"
       "统计口径与第 7 章一致：服务端在首选结果置信度达到 5% 时记录，Web 端和小程序各自保存本机历史，统计页按选定天数汇总所有设备的服务端记录。")

# 删除末尾“结束语”前的分页空段（避免出现空白页）
_children = list(doc.element.body)
for _p in list(doc.paragraphs):
    if _p.style is not None and _p.style.name == "Heading 3" and _p.text.strip() == "结束语":
        _prev = _p._p.getprevious()
        while _prev is not None and _prev.tag == qn("w:p"):
            _txt = "".join(t.text or "" for t in _prev.iter(qn("w:t"))).strip()
            if _txt == "":
                _nx = _prev.getprevious()
                _prev.getparent().remove(_prev)
                _prev = _nx
            else:
                break
        break

# 在“编码”占位之前，把第 4—9 章整体移到该位置（保持“编码/测试/安装说明书/用户使用手册/演示和答辩/结束语”占位在后）
code_heading = next(p for p in doc.paragraphs
                    if p.style is not None and p.style.name == "Heading 3" and p.text.strip() == "编码")
code_el = code_heading._p
# 收集已经追加到文末的第 4—9 章元素（从“项目版本及里程碑计划”到最后一个数据流图元素）
body_children = list(doc.element.body)
h4 = next(p for p in doc.paragraphs
          if p.style is not None and p.style.name == "Heading 3" and p.text.strip() == "项目版本及里程碑计划")
start_el = h4._p
i_start = body_children.index(start_el)
i_end = body_children.index(doc.element.body.find(qn("w:sectPr")))  # sectPr 之前
moving = body_children[i_start:i_end]
# 依次插入到 code_el 之前（保持原顺序）
for el in moving:
    code_el.addprevious(el)

doc.save(str(OUT))
print("saved", OUT)
