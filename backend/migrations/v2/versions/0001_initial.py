"""Initial v2.0 schema for a NEW isolated database only."""
from uuid import uuid4

from alembic import op

from app.models.v2_entities import BudgetAccount, Category, V2Base
from app.schemas.tickets import CategoryCode

revision = 'v2_0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    V2Base.metadata.create_all(connection)
    connection.execute(Category.__table__.insert(), [{'code':c.value, 'name':c.value.title()} for c in CategoryCode])
    connection.execute(BudgetAccount.__table__.insert().values(id=str(uuid4()), cap_micro_usd=5000000,
        usable_micro_usd=4000000, spent_micro_usd=0, reserved_micro_usd=0, disabled=False))


def downgrade():
    raise RuntimeError('Automatic destructive downgrade is disabled. Preserve source and use an approved restore plan.')
