"""A user's rating of an assistant message: neutral until they like or dislike it."""

from enum import StrEnum


class Feedback(StrEnum):
    NEUTRAL = "neutral"
    POSITIVE = "positive"
    NEGATIVE = "negative"
