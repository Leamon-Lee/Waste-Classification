from typing import Protocol

from .domain import WasteGuide


class GuideRepository(Protocol):
    def category(self, key: str, lang: str) -> str: ...
    def all(self, lang: str) -> dict[str, WasteGuide]: ...


class Knowledge:
    def __init__(self, repository: GuideRepository):
        self.repository = repository

    def search(self, lang, query=""):
        return [
            dict(label=g.label, **g.public())
            for g in self.repository.all(lang).values()
            if query.casefold() in g.name.casefold()
        ]

    def lookup(self, label, lang="en"):
        return self.repository.all(lang).get(label) or WasteGuide(
            label, "Unknown item", "Other waste", (), "🗑️", "#6B7280"
        )

    def categories(self, lang):
        return {g.category: g.info for g in self.repository.all(lang).values()}

    def category(self, key, lang):
        return self.repository.category(key, lang)
