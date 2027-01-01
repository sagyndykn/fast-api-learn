from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession, create_async_engine

from database import ASYNC_DATABASE_URL, DATABASE_URL, Base
from models.post import Post
from models.tag import Tag
from models.user import User


TEST_DATABASE_NAME = "fastapi_test_db"


@pytest.fixture(scope="session")
def test_database_url() -> URL:
    admin_url = make_url(DATABASE_URL).set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    try:
        with admin_engine.connect() as connection:
            exists = connection.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": TEST_DATABASE_NAME}
            )
            if not exists:
                connection.execute(text("CREATE DATABASE fastapi_test_db"))
    finally:
        admin_engine.dispose()

    schema_url = make_url(DATABASE_URL).set(database=TEST_DATABASE_NAME)
    schema_engine = create_engine(schema_url)
    try:
        Base.metadata.create_all(schema_engine)
    finally:
        schema_engine.dispose()

    return make_url(ASYNC_DATABASE_URL).set(database=TEST_DATABASE_NAME)


@pytest_asyncio.fixture
async def db_connection(test_database_url: URL) -> AsyncIterator[AsyncConnection]:
    engine = create_async_engine(test_database_url)
    try:
        async with engine.connect() as connection:
            transaction = await connection.begin()
            try:
                yield connection
            finally:
                await transaction.rollback()
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_connection: AsyncConnection) -> AsyncIterator[AsyncSession]:
    async with AsyncSession(
        bind=db_connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    ) as session:
        yield session


@pytest_asyncio.fixture
async def user_id(db_session: AsyncSession) -> int:
    async with db_session.begin():
        user = User(name="Integration Test User", age=22)
        db_session.add(user)
        await db_session.flush()
        return user.id
