from fastapi import FastAPI

from apps.backend.common.exception import register_exception_handlers

app = FastAPI()

register_exception_handlers(app)