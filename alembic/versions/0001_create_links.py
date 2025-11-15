"""create links table

Revision ID: 0001_create_links
Revises: 
Create Date: 2025-11-15
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_links'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'links',
        sa.Column('url', sa.String(length=2048), nullable=False),
        sa.Column('shorten_link', sa.String(length=255), nullable=False),
        sa.Column('expire_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('modified_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('soft_delete', sa.Boolean(), nullable=False, server_default=sa.text('0')),
    )
    op.create_index('ix_links_shorten_link', 'links', ['shorten_link'], unique=True)


def downgrade():
    op.drop_index('ix_links_shorten_link', table_name='links')
    op.drop_table('links')
