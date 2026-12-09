from fastapi import FastAPI

from apps.backend.app.router import register_routers
from apps.backend.common.exception import register_exception_handlers

app = FastAPI()

register_routers(app)
register_exception_handlers(app)
