import sqlalchemy as sa

from app.message.schema.feedback import Feedback

feedback_as_checked_text = sa.Enum(
    Feedback,
    name="message_feedback",
    native_enum=False,
    create_constraint=True,
    values_callable=lambda enum_class: [member.value for member in enum_class],
)
