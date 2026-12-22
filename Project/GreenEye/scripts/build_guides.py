"""
GreenEye - 一次性指南数据库构建工具
读取项目中的模型标签，为每个标签生成处理指南。
"""

import json
from collections import Counter
from pathlib import Path

# ─── 四大类的通用处理指南 ───
BASE_GUIDES = {
    "可回收物": {
        "tips": ["清洁干净后投入蓝色可回收物桶", "纸类叠放整齐，避免混入杂物", "塑料瓶压扁后再投放，减少体积", "玻璃制品轻拿轻放，注意安全"],
        "color": "#3B82F6", "icon": "♻️",
    },
    "有害垃圾": {
        "tips": ["轻拿轻放，防止破损泄漏", "包裹好后投入红色有害垃圾桶", "电池不要混入其他垃圾，单独收集", "过期药品请保留包装后投放"],
        "color": "#EF4444", "icon": "☣️",
    },
    "厨余垃圾": {
        "tips": ["沥干水分后再投放", "将包装物分离，只投放厨余部分", "避免混入牙签、纸巾等杂物", "大骨棒属于其他垃圾，请区分投放"],
        "color": "#10B981", "icon": "🍃",
    },
    "其他垃圾": {
        "tips": ["尽量沥干水分后投入灰色其他垃圾桶", "大件垃圾应另行处理", "不确定分类的物品可投其他垃圾桶", "陶瓷碎片请小心包裹后再投放"],
        "color": "#6B7280", "icon": "🗑️",
    },
    "其它垃圾": {
        "tips": ["尽量沥干水分后投入灰色其他垃圾桶", "大件垃圾应另行处理", "不确定分类的物品可投其他垃圾桶"],
        "color": "#6B7280", "icon": "🗑️",
    },
}

CATEGORY_ALIAS = {"其它垃圾": "其他垃圾"}


def get_category(label):
    if "-" in label:
        cat = label.split("-")[0]
        return CATEGORY_ALIAS.get(cat, cat)
    return "其他垃圾"


def get_item(label):
    if "-" in label:
        return label.split("-", 1)[1]
    return label


# 特定物品补充提示
ITEM_TIPS = {
    "电池": ["电池含有重金属，请单独投入有害垃圾桶"],
    "纽扣电池": ["纽扣电池含汞，务必投入有害垃圾桶"],
    "温度计": ["水银温度计易碎，请小心包裹后投放"],
    "药片": ["过期药品和药片请投入有害垃圾桶"],
    "杀虫剂": ["确认罐内已用空后再投放"],
    "手机": ["废旧手机含有贵金属和有害物质，建议专业回收"],
    "充电宝": ["充电宝含锂电池，建议专业回收"],
    "电路板": ["电路板含重金属，建议专项回收"],
    "电视机": ["废旧电视机属于电子垃圾，建议专业回收"],
    "显示器": ["废旧显示器含铅汞，需要专业回收处理"],
    "破碎陶瓷": ["陶瓷碎片请用纸或布包裹，避免划伤清洁人员"],
    "茶壶碎片": ["陶瓷碎片请小心包裹后投放至其他垃圾桶"],
    "奶茶杯": ["奶茶杯属于其他垃圾，请沥干后投放"],
    "一次性杯子": ["一次性杯子属于其他垃圾"],
    "餐盒": ["一次性餐盒属于其他垃圾，请沥干后投放"],
    "创可贴": ["使用后的创可贴属于其他垃圾"],
    "口罩": ["使用过的口罩属于其他垃圾"],
    "烟蒂": ["烟蒂请确保已熄灭后再投放"],
    "牙刷": ["牙刷属于其他垃圾"],
    "果壳": ["果壳根据所在类别区别投放：厨余垃圾-果壳可作厨余处理"],
    "洗发水瓶": ["洗发水瓶请清洗后投放至可回收物桶"],
    "饮料瓶": ["饮料瓶请压扁后投放，瓶盖可分离回收"],
    "纸箱": ["纸箱请压扁折叠后投放"],
    "玻璃瓶": ["玻璃瓶轻拿轻放，投入可回收物桶"],
    "酒瓶": ["酒瓶轻拿轻放，投入可回收物桶"],
    "沙发": ["大型家具请预约回收或投放至大件垃圾站"],
    "桌子": ["大型家具请预约回收或投放至大件垃圾站"],
}


def generate_guide(label):
    category = get_category(label)
    item = get_item(label)
    base = BASE_GUIDES.get(category, BASE_GUIDES["其他垃圾"])
    tips = list(base["tips"])
    for keyword, extra in ITEM_TIPS.items():
        if keyword in item or keyword in label:
            for t in extra:
                if t not in tips:
                    tips.append(t)
    info = {
        "可回收物": {"color": "#3B82F6", "icon": "♻️", "label": "可回收垃圾"},
        "有害垃圾": {"color": "#EF4444", "icon": "☣️", "label": "有害垃圾"},
        "厨余垃圾": {"color": "#10B981", "icon": "🍃", "label": "厨余垃圾"},
        "其他垃圾": {"color": "#6B7280", "icon": "🗑️", "label": "其他垃圾"},
    }.get(category, {"color": "#6B7280", "icon": "🗑️", "label": "其他垃圾"})
    return {"display_name": item, "category": info["label"], "color": info["color"], "icon": info["icon"], "tips": tips}


def build_from_model(labels):
    guides = {}
    for label in labels:
        label = label.strip()
        if label:
            guides[label] = generate_guide(label)
    return guides


def main():
    print("=" * 50)
    print("GreenEye - Waste guide builder")
    print("=" * 50)

    data = Path(__file__).resolve().parents[1] / "data"
    labels = json.loads((data / "model_labels.json").read_text(encoding="utf8"))["labels"]
    guides = build_from_model(labels)
    if not guides or len(guides) != len(labels):
        raise ValueError("Expected unique, nonempty model labels.")
    output_path = data / "guides.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(guides, f, ensure_ascii=False, indent=2)

    cats = Counter()
    for label in guides:
        cats[get_category(label)] += 1
    print(f"\nSaved {len(guides)} guides to {output_path}")
    print(f"Categories: {len(cats)}")


if __name__ == "__main__":
    main()
