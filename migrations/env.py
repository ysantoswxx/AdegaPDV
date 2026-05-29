"""
Configuração do ambiente de migrações do Alembic.

Este arquivo conecta o Alembic aos modelos da aplicação para que as
migrações sejam geradas automaticamente com base nas alterações de schema.
"""

from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

from dotenv import load_dotenv
import os

# Importa a Base e todos os modelos para que o Alembic os detecte
from app.database import Base
from app.database import Usuario, Categoria, Produto  # noqa: F401

load_dotenv()

# ---------------------------------------------------------------------------
# Configuração do Alembic
# ---------------------------------------------------------------------------

config = context.config
config.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL", "sqlite:///./adega_pdv.db"))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


# ---------------------------------------------------------------------------
# Funções de migração
# ---------------------------------------------------------------------------

def run_migrations_offline() -> None:
    """Executa as migrações no modo offline (sem conexão ativa)."""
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
    """Executa as migrações no modo online (com conexão ativa)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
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
