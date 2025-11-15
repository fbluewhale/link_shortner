"""Generic Alembic migration script template.
This is a minimal template; Alembic will not necessarily use it directly from
this repository because we will add a concrete migration file under versions/.
"""
<%text>
from alembic import op
import sqlalchemy as sa
</%text>

"""
Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""

def upgrade():
    pass


def downgrade():
    pass
