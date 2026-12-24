from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase,sessionmaker 

DATABASE_URL = ("postgresql+psycopg://postgres:postgres@localhost:5432/fastapi_db")

engine = create_engine(
    DATABASE_URL,
    echo = True
)

SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with SessionLocal() as db:
        yield db