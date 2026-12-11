from pydantic import BaseModel


class ApiResponse[T](BaseModel):
    """Envelope for every endpoint: a message for people, plus the payload or None."""

    message: str
    data: T
