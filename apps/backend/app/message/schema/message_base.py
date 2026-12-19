from sqlmodel import SQLModel


class MessageBase(SQLModel):
    role: str
    content: str
