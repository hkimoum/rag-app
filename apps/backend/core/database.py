from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

from apps.backend.core.config import settings

engine = create_engine(str(settings.DATABASE_URL), pool_pre_ping=True)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
