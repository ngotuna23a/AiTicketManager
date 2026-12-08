"""Add support workflow without rebuilding tickets or modifying revision0001."""
from alembic import op
import sqlalchemy as sa

revision = 'v2_0002'
down_revision = 'v2_0001'
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    # 0001 historically creates current ORM metadata. Fresh head initialization
    # already has these objects; true old0001 upgrades need the additive DDL.
    if 'assignee_id' not in {c['name'] for c in inspector.get_columns('tickets')}:
        op.execute('ALTER TABLE tickets ADD COLUMN assignee_id INTEGER REFERENCES users(id)')
    if 'ix_tickets_assignee_status' not in {i['name'] for i in inspector.get_indexes('tickets')}:
        op.create_index('ix_tickets_assignee_status', 'tickets', ['assignee_id', 'status', 'updated_at', 'id'])
    if not inspector.has_table('ticket_messages'):
        op.create_table('ticket_messages',
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('ticket_id', sa.Integer(), sa.ForeignKey('tickets.id', ondelete='CASCADE'), nullable=False),
            sa.Column('sender_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
            sa.Column('body', sa.Text(), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
            sa.CheckConstraint('length(trim(body)) BETWEEN 1 AND 4000'), sqlite_autoincrement=True)
        op.create_index('ix_messages_ticket_id', 'ticket_messages', ['ticket_id', 'id'])


def downgrade():
    raise RuntimeError('Destructive downgrade disabled; restore an approved synthetic backup with matching source.')
