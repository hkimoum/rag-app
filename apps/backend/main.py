from app.router import register_routers
from common.exception import register_exception_handlers
from fastapi import FastAPI

app = FastAPI()

register_routers(app)
register_exception_handlers(app)
