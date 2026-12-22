"""Adopt existing GreenEye SQLite logs without changing their rows."""

import sqlalchemy as sa
from alembic import op

revision = "001_recognition"
down_revision = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("recognition_log"):
        op.create_table(
            "recognition_log",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("label", sa.Text, nullable=False),
            sa.Column("display_name", sa.Text, nullable=False),
            sa.Column("category", sa.Text, nullable=False),
            sa.Column("confidence", sa.Float, nullable=False),
            sa.Column("inference_ms", sa.Float, nullable=False, server_default="0"),
            sa.Column(
                "created_at",
                sa.Text,
                nullable=False,
                server_default=sa.text("(datetime('now','localtime'))"),
            ),
            sqlite_autoincrement=True,
        )
    if not any(
        i["name"] == "idx_log_created" for i in inspector.get_indexes("recognition_log")
    ):
        op.create_index("idx_log_created", "recognition_log", ["created_at"])


def downgrade():
    raise RuntimeError(
        "The baseline migration preserves existing records and cannot be reversed automatically."
    )
