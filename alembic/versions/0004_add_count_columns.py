"""add persisted count columns to evaluated_sources

Revision ID: 0004_add_count_columns
Revises: 0003_add_sensitivity_columns
Create Date: 2026-12-12

Adds four nullable columns so the result page shows what the rating actually counted
instead of re-deriving it (Marc decision 2026-12-12). NULL = written before this
migration; the result page then falls back to the old re-derivation.

  evaluated_sources.cited_by      VARCHAR(20)  — model leg(s) that cited the source
  evaluated_sources.counted_for   VARCHAR(20)  — leg(s) whose threshold count included it
  evaluated_sources.count_reason  VARCHAR(200) — reason code why it did not count
  evaluated_sources.in_registry   BOOLEAN      — domain was in the registry at analysis time
                                                 (review 2026-12-12: "no longer in the registry")

Append-only: no existing column is modified, no row data is changed. The same columns are
added at startup by api._migrate_evaluated_sources (the server uses the startup path).
"""

from __future__ import annotations

import logging

import sqlalchemy as sa
from alembic import op

revision = "0004_add_count_columns"
down_revision = "0003_add_sensitivity_columns"
branch_labels = None
depends_on = None

logger = logging.getLogger(__name__)

_COLS = (("cited_by", 20), ("counted_for", 20), ("count_reason", 200))
_BOOL_COLS = ("in_registry",)


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "evaluated_sources" not in inspector.get_table_names():
        print("[migration 0004] evaluated_sources table not found — skipping")
        return
    existing = {c["name"] for c in inspector.get_columns("evaluated_sources")}
    todo = [(n, l) for n, l in _COLS if n not in existing]
    todo_bool = [n for n in _BOOL_COLS if n not in existing]
    if not todo and not todo_bool:
        print("[migration 0004] count columns already exist — skipping")
        return
    with op.batch_alter_table("evaluated_sources") as batch_op:
        for name, length in todo:
            batch_op.add_column(sa.Column(name, sa.String(length), nullable=True))
            logger.info("[migration 0004] added evaluated_sources.%s", name)
            print(f"[migration 0004] added evaluated_sources.{name}")
        for name in todo_bool:
            batch_op.add_column(sa.Column(name, sa.Boolean(), nullable=True))
            logger.info("[migration 0004] added evaluated_sources.%s", name)
            print(f"[migration 0004] added evaluated_sources.{name}")


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "evaluated_sources" not in inspector.get_table_names():
        return
    existing = {c["name"] for c in inspector.get_columns("evaluated_sources")}
    with op.batch_alter_table("evaluated_sources") as batch_op:
        for name in [n for n, _ in _COLS] + list(_BOOL_COLS):
            if name in existing:
                batch_op.drop_column(name)
