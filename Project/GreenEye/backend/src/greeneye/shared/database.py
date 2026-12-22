from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, Float, Index, Text, create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Log(Base):
    __tablename__ = "recognition_log"
    __table_args__ = (
        Index("idx_log_created", "created_at"),
        {"sqlite_autoincrement": True},
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(Text)
    display_name: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    inference_ms: Mapped[float] = mapped_column(Float, server_default="0")
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("(datetime('now', 'localtime'))")
    )


def database(path: Path):
    engine = create_engine(
        URL.create("sqlite", database=str(path)),
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def configure(connection, _):
        connection.execute("PRAGMA synchronous=NORMAL")

    return sessionmaker(engine), engine


def migrate(engine):
    cfg = Config()
    cfg.set_main_option(
        "script_location", str(Path(__file__).resolve().parents[3] / "migrations")
    )
    with engine.begin() as conn:
        conn.exec_driver_sql("PRAGMA journal_mode=WAL")
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")
