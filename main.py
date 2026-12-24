from fastapi import FastAPI
from routers.user_router import router
from database import Base, engine
from models.user import User

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router)

@app.get("/")
def read_root():
    return {"message" : "Project running"}
