"""create link_views table

Revision ID: 0002_create_link_views
Revises: 0001_create_links
Create Date: 2025-11-15
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_create_link_views'
down_revision = '0001_create_links'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'link_views',
        sa.Column('link_id', sa.Integer(), sa.ForeignKey('links.id'), nullable=False),
        sa.Column('user_ip', sa.String(length=45), nullable=False),
        sa.Column('viewed_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('modified_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('soft_delete', sa.Boolean(), nullable=False, server_default=sa.text('0')),
    )
    op.create_index('ix_link_views_link_id', 'link_views', ['link_id'])


def downgrade():
    op.drop_index('ix_link_views_link_id', table_name='link_views')
    op.drop_table('link_views')
