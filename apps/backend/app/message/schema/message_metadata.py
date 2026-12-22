"""Extra facts stored with a message: which model wrote it and how many tokens it used."""

from sqlmodel import SQLModel


class TokenUsage(SQLModel):
    """Tokens a model reply used, counted for the prompt, the answer, and both."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0


class MessageMetadata(SQLModel):
    """Model name and token usage of an assistant message."""

    model: str | None = None
    usage: TokenUsage | None = None

    @classmethod
    def from_usage(
        cls, model: str | None, usage_counters: dict[str, int]
    ) -> "MessageMetadata":
        """Build metadata from streamed counters, leaving usage empty when none arrived."""
        if not usage_counters:
            return cls(model=model, usage=None)
        return cls(model=model, usage=TokenUsage.model_validate(usage_counters))
