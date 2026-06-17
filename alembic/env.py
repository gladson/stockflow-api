"""Alembic environment configuration for SQLite + inventory models."""

import sys
from pathlib import Path
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool, text
from sqlalchemy import event

from alembic import context

# Ensure the project root is on sys.path so `inventory` package is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]) + "/src")

# Alembic Config object
config = context.config

# Set up Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Import all ORM models so Alembic autogenerate can detect them
from inventory.infrastructure.persistence.database import Base
from inventory.infrastructure.persistence.models import (  # noqa: F401
    product_model,
    category_model,
    stock_item_model,
    stock_movement_model,
    supplier_model,
    user_model,
)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    Enables PRAGMA foreign_keys = ON for SQLite connections.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    # Enable foreign keys on SQLite connections
    @event.listens_for(connectable, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    with connectable.connect() as connection:
        connection.execute(text("PRAGMA foreign_keys = ON"))
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,  # Required for SQLite ALTER TABLE support
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
