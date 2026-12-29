from fastapi import Depends
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.user import User


class AuthRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(
        self, name: str, age: int, email: str, password_hash: str
    ) -> User | None:
        async with self.db.begin():
            statement = (
                insert(User)
                .values(name=name, age=age, email=email, password_hash=password_hash)
                .on_conflict_do_nothing(index_elements=[func.lower(User.email)])
                .returning(User)
            )
            return await self.db.scalar(statement)

    async def find_by_email(self, email: str) -> User | None:
        async with self.db.begin():
            statement = select(User).where(func.lower(User.email) == func.lower(email))
            return await self.db.scalar(statement)

    async def find_by_id(self, user_id: int) -> User | None:
        async with self.db.begin():
            return await self.db.get(User, user_id)


async def get_auth_repository(db: AsyncSession = Depends(get_db)) -> AuthRepository:
    return AuthRepository(db)
