"""Unify User model with role attribute and detach Recipient from User.

Revision ID: 002_unified_user_model
Revises: 8e9a25cfc529
Create Date: 2026-12-24 09:15:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "002_unified_user_model"
down_revision: str | Sequence[str] | None = "8e9a25cfc529"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

user_role_enum = sa.Enum(
    "GESTIONNAIRE",
    "LIVREUR",
    "CLIENT_EXPEDITEUR",
    name="userrole",
)
vehicle_type_enum = sa.Enum("car", "bike", "bycicle", "truck", name="vehicletype")


def upgrade() -> None:
    """Replace joined-table User inheritance with unified User table + standalone recipients."""
    bind = op.get_bind()
    user_role_enum.create(bind, checkfirst=True)

    op.drop_constraint("parcels_client_id_fkey", "parcels", type_="foreignkey")
    op.drop_constraint("parcels_courier_id_fkey", "parcels", type_="foreignkey")

    op.drop_table("couriers")
    op.drop_table("logistic_managers")
    op.drop_table("clients")

    op.drop_constraint("recipients_id_fkey", "recipients", type_="foreignkey")
    op.add_column("recipients", sa.Column("last_name", sa.String(length=100), nullable=False))
    op.add_column("recipients", sa.Column("first_name", sa.String(length=100), nullable=False))
    op.add_column("recipients", sa.Column("phone", sa.String(length=30), nullable=False))

    op.drop_column("users", "user_type")
    op.add_column("users", sa.Column("email", sa.String(length=255), nullable=False))
    op.add_column("users", sa.Column("role", user_role_enum, nullable=False))
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.add_column("users", sa.Column("address", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("vehicle", vehicle_type_enum, nullable=True))
    op.add_column("users", sa.Column("zone_id", sa.Integer(), nullable=True))

    op.create_unique_constraint("uq_users_email", "users", ["email"])
    op.create_foreign_key("fk_users_zone_id", "users", "zones", ["zone_id"], ["id"])
    op.create_foreign_key("parcels_client_id_fkey", "parcels", "users", ["client_id"], ["id"])
    op.create_foreign_key("parcels_courier_id_fkey", "parcels", "users", ["courier_id"], ["id"])


def downgrade() -> None:
    """Restore joined-table inheritance tables (schema only)."""
    op.drop_constraint("parcels_courier_id_fkey", "parcels", type_="foreignkey")
    op.drop_constraint("parcels_client_id_fkey", "parcels", type_="foreignkey")
    op.drop_constraint("fk_users_zone_id", "users", type_="foreignkey")
    op.drop_constraint("uq_users_email", "users", type_="unique")

    op.drop_column("users", "zone_id")
    op.drop_column("users", "vehicle")
    op.drop_column("users", "address")
    op.drop_column("users", "created_at")
    op.drop_column("users", "is_active")
    op.drop_column("users", "role")
    op.drop_column("users", "email")
    op.add_column("users", sa.Column("user_type", sa.String(length=50), nullable=False))

    op.drop_column("recipients", "phone")
    op.drop_column("recipients", "first_name")
    op.drop_column("recipients", "last_name")
    op.create_foreign_key(
        "recipients_id_fkey", "recipients", "users", ["id"], ["id"], ondelete="CASCADE"
    )

    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "logistic_managers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "couriers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("vehicle", vehicle_type_enum, nullable=False),
        sa.Column("zone_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["zone_id"], ["zones.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_foreign_key("parcels_client_id_fkey", "parcels", "clients", ["client_id"], ["id"])
    op.create_foreign_key("parcels_courier_id_fkey", "parcels", "couriers", ["courier_id"], ["id"])

    user_role_enum.drop(op.get_bind(), checkfirst=True)
