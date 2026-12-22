"""Fails when the SQLModel models and the Alembic migrations describe different schemas."""

from pathlib import Path

from alembic import command
from alembic.config import Config

ALEMBIC_CONFIG = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_migrations_match_models() -> None:
    # conftest already upgraded the test database to head; any diff means a migration is missing.
    command.check(Config(str(ALEMBIC_CONFIG)))
