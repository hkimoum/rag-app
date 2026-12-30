from pathlib import Path

from alembic import command
from alembic.config import Config

ALEMBIC_CONFIG = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_migrations_match_models() -> None:
    command.check(Config(str(ALEMBIC_CONFIG)))
