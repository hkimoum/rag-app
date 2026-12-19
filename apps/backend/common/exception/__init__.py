from fastapi import FastAPI

from common.exception.http_error import register as register_http_error
from common.exception.internal_error import register as register_internal_error
from common.exception.not_found import register as register_not_found
from common.exception.validation_error import register as register_validation_error


def register_exception_handlers(app: FastAPI) -> None:
    register_not_found(app)
    register_http_error(app)
    register_validation_error(app)
    register_internal_error(app)
