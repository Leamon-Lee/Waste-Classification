from dataclasses import dataclass


@dataclass(frozen=True)
class WasteGuide:
    label: str
    name: str
    category: str
    tips: tuple[str, ...]
    icon: str
    color: str

    @property
    def info(self):
        return {"label": self.category, "icon": self.icon, "color": self.color}

    def public(self):
        return {
            "display_name": self.name,
            "category": self.category,
            "tips": self.tips,
            "icon": self.icon,
            "color": self.color,
        }
