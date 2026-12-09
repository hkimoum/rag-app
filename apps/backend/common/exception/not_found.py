from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFoundException(Exception):
    """Exception raised when a requested resource is not found."""

    def __init__(self, message: str = "Resource not found"):
        self.message = message
        super().__init__(self.message)


def register(app: FastAPI) -> None:

    @app.exception_handler(NotFoundException)
    async def not_found_exception_handler(
        request: Request,
        exception: NotFoundException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"message": exception.message},
        )
