
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.core.database import Base

# Import all models so SQLAlchemy registers their tables.
# Keep these imports aligned with the model files in app/models.
from app.models.user import User
from app.models.opportunity import Opportunity, OpportunitySkill

# Import the remaining models so Alembic can discover their tables.
# These imports assume the corresponding filenames/classes exist.
from app.models.student_profile import StudentProfile
from app.models.company_profile import CompanyProfile
from app.models.faculty_profile import FacultyProfile
from app.models.skill import Skill

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Use all registered SQLAlchemy tables as migration metadata.
target_metadata = Base.metadata


def get_database_url():
    """Get the database URL from the application settings."""
    return settings.sqlalchemy_database_url


def run_migrations_offline() -> None:
    """Run migrations without opening a database connection."""
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using the application's database URL."""
    connectable = engine_from_config(
        {"sqlalchemy.url": get_database_url()},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
