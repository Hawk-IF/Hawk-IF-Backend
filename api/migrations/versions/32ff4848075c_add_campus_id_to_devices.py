
"""add campus_id to devices

Revision ID: 32ff4848075c
Revises: 96ace17cc3dc
Create Date: 2026-12-02 23:10:25.669055
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "32ff4848075c"
down_revision: Union[str, Sequence[str], None] = "96ace17cc3dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "devices",
        sa.Column("campus_id", sa.Uuid(), nullable=True),
    )

    op.execute("""
        UPDATE devices AS d
        SET campus_id = s.campus_id
        FROM rooms AS r
        JOIN floors AS f ON f.id = r.floor_id
        JOIN sections AS s ON s.id = f.section_id
        WHERE d.room_id = r.id
    """)

    op.alter_column(
        "devices",
        "campus_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )

    op.create_index(
        "ix_devices_campus_id",
        "devices",
        ["campus_id"],
        unique=False,
    )

    op.create_foreign_key(
        "fk_devices_campus_id_campuses",
        "devices",
        "campuses",
        ["campus_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_devices_campus_id_campuses",
        "devices",
        type_="foreignkey",
    )

    op.drop_index(
        "ix_devices_campus_id",
        table_name="devices",
    )

    op.drop_column("devices", "campus_id")
