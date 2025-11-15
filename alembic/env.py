from __future__ import with_statement

import os
from logging.config import fileConfig

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
try:
    # prefer project's Base metadata
    from src.models.base import Base as BaseModel, BaseMixin
    target_metadata = BaseModel.metadata
except Exception:
    target_metadata = None


def get_url():
    # prefer environment variable or Config constant
    return os.getenv("DATABASE_URL", config.get_main_option("sqlalchemy.url"))


def run_migrations_offline():
    url = get_url()
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    # Use project's engine when possible so the same connection settings are used
    try:
        from src.extensions import get_engine

        engine = get_engine()
        connection = engine.connect()
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with connection.begin():
            context.run_migrations()
        connection.close()
    except Exception:
        # fallback to engine_from_config if project engine unavailable
        from sqlalchemy import engine_from_config, pool

        connectable = engine_from_config(
            config.get_section(config.config_ini_section),
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
        )

        with connectable.connect() as connection:
            context.configure(connection=connection, target_metadata=target_metadata)
            with context.begin_transaction():
                context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
