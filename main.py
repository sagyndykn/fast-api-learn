from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from core.exception_handler import http_exception_handler,validation_exception_handler,app_exception_handler,global_exception_handler
from exceptions.app_exceptions import AppException
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from routers.post_router import router as post_router
from database import engine
from routers.tag_router import router as tag_router
from contextlib import asynccontextmanager
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()

app = FastAPI(version = "0.2.0",lifespan=lifespan)

app.include_router(user_router)
app.include_router(post_router)
app.include_router(tag_router)
app.include_router(auth_router)
app.exception_handler(HTTPException)(http_exception_handler)
app.exception_handler(RequestValidationError)(validation_exception_handler)
app.exception_handler(AppException)(app_exception_handler)
app.exception_handler(Exception)(global_exception_handler)
@app.get("/")
async def read_root():
    return {"message" : "Project running"}
