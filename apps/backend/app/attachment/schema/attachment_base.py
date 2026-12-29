from sqlmodel import Field, SQLModel


class AttachmentBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
