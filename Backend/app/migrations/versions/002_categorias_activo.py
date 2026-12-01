"""Agregar categorias.activo - RFC 0002

Permite ocultar una categoría del menú sin borrarla, conservando sus
productos y el historial de ventas. Reemplaza el ALTER TABLE manual que
antes se ejecutaba en init_db() (app/config/database.py).

Las categorías existentes quedan activas (valor por defecto TRUE).

Revision ID: 002
Revises: 001
Create Date: 2026-12-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Identificadores usados por Alembic.
revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("categorias", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "activo",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("categorias", schema=None) as batch_op:
        batch_op.drop_column("activo")
