from typing import Any

from fastapi.responses import JSONResponse

from common.schema.api_response import ApiResponse


def error_response(
    status_code: int,
    message: str,
    data: Any = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Errors use the same envelope as successful responses: {"message", "data"}."""
    body = ApiResponse[Any](message=message, data=data)
    return JSONResponse(
        status_code=status_code, content=body.model_dump(mode="json"), headers=headers
    )
