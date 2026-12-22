from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class DateRange:
    days: int

    def bounds(self, now: datetime):
        if not 1 <= self.days <= 365:
            raise ValueError("Choose between 1 and 365 days.")
        start = now.replace(hour=0, minute=0, second=0) - timedelta(days=self.days - 1)
        return start.isoformat(" ", timespec="seconds"), now.isoformat(
            " ", timespec="seconds"
        )
