from sqlalchemy.orm import DeclarativeBase 

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker
)

DATABASE_URL = ("postgresql+psycopg://postgres:postgres@localhost:5432/fastapi_db")
ASYNC_DATABASE_URL = ("postgresql+asyncpg://postgres:postgres@localhost:5432/fastapi_db")

engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo = True
)

SessionLocal = async_sessionmaker(bind=engine,expire_on_commit=False)

class Base(DeclarativeBase):
    pass
 
async def get_db():
    async with SessionLocal() as db:
        yield db