"""add composite index on workflows (app_id, created_at)

Revision ID: f8e1a4b7c2d3
Revises: c3d4e5f6a7b8
Create Date: 2026-06-29 12:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "f8e1a4b7c2d3"
down_revision = "c3d4e5f6a7b8"
branch_labels = None
depends_on = None


def _is_pg(conn):
    return conn.dialect.name == "postgresql"


def upgrade():
    conn = op.get_bind()

    if _is_pg(conn):
        # `CREATE INDEX CONCURRENTLY` cannot run within a transaction, so use the `autocommit_block`
        # context manager to wrap the index creation statement. This avoids holding a write lock on
        # the (potentially very large) `workflows` table while the index is built.
        # Reference:
        #
        # - https://www.postgresql.org/docs/current/sql-createindex.html
        # - https://alembic.sqlalchemy.org/en/latest/api/runtime.html#alembic.runtime.migration.MigrationContext.autocommit_block
        with op.get_context().autocommit_block():
            op.create_index(
                "workflow_app_id_created_at_idx",
                "workflows",
                ["app_id", sa.literal_column("created_at DESC")],
                unique=False,
                postgresql_concurrently=True,
            )
    else:
        op.create_index(
            "workflow_app_id_created_at_idx",
            "workflows",
            ["app_id", sa.literal_column("created_at DESC")],
            unique=False,
        )


def downgrade():
    conn = op.get_bind()

    if _is_pg(conn):
        # `DROP INDEX CONCURRENTLY` cannot run within a transaction, so use the `autocommit_block`
        # context manager as well.
        with op.get_context().autocommit_block():
            op.drop_index(
                "workflow_app_id_created_at_idx",
                table_name="workflows",
                postgresql_concurrently=True,
            )
    else:
        op.drop_index("workflow_app_id_created_at_idx", table_name="workflows")
