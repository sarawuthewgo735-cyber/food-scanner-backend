from logging.config import fileConfig

from alembic import context

from app.core.database import engine
from app.models import Base

fileConfig(context.config.config_file_name, encoding="utf-8")

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
