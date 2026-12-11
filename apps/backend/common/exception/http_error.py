from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from common.exception.error_response import error_response


def register(app: FastAPI) -> None:
    # Starlette's class also catches FastAPI's HTTPException and framework errors
    # such as unknown routes (404) and wrong methods (405).
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exception: StarletteHTTPException,
    ) -> JSONResponse:
        return error_response(
            exception.status_code, str(exception.detail), headers=exception.headers
        )
