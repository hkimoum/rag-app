from langfuse import Langfuse

from core.config import settings

langfuse = Langfuse(
    public_key=settings.LANGFUSE_PUBLIC_KEY,
    secret_key=settings.LANGFUSE_SECRET_KEY.get_secret_value(),
    base_url=settings.LANGFUSE_BASE_URL,
    environment=settings.FASTAPI_ENV,
    tracing_enabled=settings.LANGFUSE_TRACING_ENABLED,
)
