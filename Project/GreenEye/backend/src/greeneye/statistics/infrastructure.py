from sqlalchemy import func, select

from ..shared.database import Log


class SqlStatisticsReader:
    def __init__(self, sessions):
        self.sessions = sessions

    def summary(self, start, end):
        period = Log.created_at.between(start, end)
        count = func.count().label("count")
        day = func.date(Log.created_at).label("day")
        with self.sessions() as db:
            total, avg = db.execute(
                select(count, func.avg(Log.confidence)).where(period)
            ).one()
            unique = db.scalar(
                select(func.count(func.distinct(Log.label))).where(period)
            )

            def rows(stmt):
                return [dict(row) for row in db.execute(stmt.where(period)).mappings()]

            return {
                "total": total,
                "unique_items": unique,
                "avg_confidence": round((avg or 0) * 100, 1),
                "categories": rows(
                    select(Log.category, count)
                    .group_by(Log.category)
                    .order_by(count.desc())
                ),
                "daily": rows(select(day, count).group_by(day).order_by(day)),
                "top_items": rows(
                    select(Log.label, func.min(Log.category).label("category"), count)
                    .group_by(Log.label)
                    .order_by(count.desc(), Log.label)
                    .limit(20)
                ),
            }

    def export(self, start, end):
        with self.sessions() as db:
            stmt = (
                select(Log.__table__)
                .where(Log.created_at.between(start, end))
                .order_by(Log.created_at.desc(), Log.id.desc())
                .limit(10000)
            )
            return [dict(row) for row in db.execute(stmt).mappings()]
