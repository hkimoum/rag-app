from pydantic import field_validator
from sqlmodel import Field, SQLModel


class ConversationUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)

    # None is only the "not sent" default; both columns are NOT NULL, so an explicit null is rejected.
    @field_validator("title", "description")
    @classmethod
    def _reject_explicit_null(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("may be omitted but not null")
        return value
