from fastapi import FastAPI

from apps.backend.common.exception.not_found import register as register_not_found


def register_exception_handlers(app: FastAPI) -> None:
    register_not_found(app)
