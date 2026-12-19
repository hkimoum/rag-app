from sqlmodel import Field, SQLModel


class ConversationBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="Description of the conversation", max_length=255)
