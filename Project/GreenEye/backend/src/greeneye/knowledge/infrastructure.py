import json

from .domain import WasteGuide


class JsonGuideRepository:
    def __init__(self, root):
        guides = json.loads((root / "guides.json").read_text(encoding="utf8"))
        tr = json.loads((root / "translations.json").read_text(encoding="utf8"))
        self.catalog = {"zh": {}, "en": {}}
        self.categories = {}
        for label, row in guides.items():
            if (
                label not in tr["names"]
                or row["category"] not in tr["categories"]
                or any(t not in tr["tips"] for t in row["tips"])
            ):
                raise ValueError(
                    "Incomplete English guide translations. Update translations.json."
                )
            category = row["category"]
            zh = {"可回收垃圾": "可回收物", "其它垃圾": "其他垃圾"}.get(
                category, category
            )
            english = tr["categories"][category]
            for key in (zh, category, english):
                self.categories[key] = {"zh": zh, "en": english}
            for lang in self.catalog:
                name = row["display_name"] if lang == "zh" else tr["names"][label]
                tips = tuple(t if lang == "zh" else tr["tips"][t] for t in row["tips"])
                self.catalog[lang][label] = WasteGuide(
                    label,
                    name,
                    self.categories[category][lang],
                    tips,
                    row["icon"],
                    row["color"],
                )
        self.categories["其它垃圾"] = self.categories["其他垃圾"]

    def category(self, key, lang):
        return self.categories.get(key, self.categories["其他垃圾"])[lang]

    def all(self, lang):
        return self.catalog[lang]
