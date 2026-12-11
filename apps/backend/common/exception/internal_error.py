from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from common.exception.error_response import error_response


def register(app: FastAPI) -> None:
    # Unhandled errors: a generic message only, so internals never leak to clients.
    # Starlette still re-raises after this response, so the traceback is logged.
    @app.exception_handler(Exception)
    async def internal_exception_handler(
        request: Request,
        exception: Exception,
    ) -> JSONResponse:
        return error_response(500, "Internal server error")
