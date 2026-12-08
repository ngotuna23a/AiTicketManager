"""Connection supplied by safe new-database initializer; no env/credential loading."""
from alembic import context

connection = context.config.attributes.get('connection')
if connection is None:
    raise RuntimeError('Use the new-database initializer; arbitrary database URLs are not accepted.')
context.configure(connection=connection)
with context.begin_transaction():
    context.run_migrations()
