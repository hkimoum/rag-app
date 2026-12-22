from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.router import register_routers
from common.exception import register_exception_handlers

app = FastAPI()

origins = ["http://localhost:3001"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_routers(app)
register_exception_handlers(app)
