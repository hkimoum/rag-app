from sqlmodel import SQLModel

from app.message.schema.feedback import Feedback


class MessageFeedbackUpdate(SQLModel):
    feedback: Feedback
