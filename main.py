from fastapi import FastAPI
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from routers.post_router import router as post_router
from database import engine
from routers.tag_router import router as tag_router
from contextlib import asynccontextmanager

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

@app.get("/")
async def read_root():
    return {"message" : "Project running"}
