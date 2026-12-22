from datetime import datetime
from typing import Protocol

from ..knowledge.application import Knowledge
from .domain import DateRange


class StatisticsReader(Protocol):
    def summary(self, start: str, end: str) -> dict: ...
    def export(self, start: str, end: str) -> list[dict]: ...


class Statistics:
    def __init__(self, reader: StatisticsReader, knowledge: Knowledge):
        self.reader = reader
        self.knowledge = knowledge

    def localize(self, rows, lang):
        for row in rows:
            row["display_name"] = self.knowledge.lookup(row["label"], lang).name
            row["category"] = self.knowledge.category(row["category"], lang)
        return rows

    def export(self, days, lang):
        return self.localize(
            self.reader.export(*DateRange(days).bounds(datetime.now())), lang
        )

    def summary(self, days, lang):
        start, end = DateRange(days).bounds(datetime.now())
        data = self.reader.summary(start, end)
        info = self.knowledge.categories(lang)
        counts = {}
        for row in data["categories"]:
            key = self.knowledge.category(row["category"], lang)
            counts[key] = counts.get(key, 0) + row["count"]
        data["categories"] = [
            {
                "category": k,
                "count": counts[k],
                "color": info[k]["color"],
                "icon": info[k]["icon"],
            }
            for k in sorted(counts, key=counts.get, reverse=True)
        ]
        self.localize(data["top_items"], lang)
        return dict(
            **data,
            range_days=days,
            start_date=start,
            end_date=end,
            category_info={k: info[k] for k in counts},
        )
