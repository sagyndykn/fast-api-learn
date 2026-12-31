from datetime import datetime, timezone

from fastapi import Depends
from sqlalchemy import select
from database import get_db
from models.refresh_token import RefreshToken
from sqlalchemy.ext.asyncio import AsyncSession

class RefreshTokenRepository:

    def __init__(self,db:AsyncSession):
        self.db = db

    async def save(self,user_id: int,token_hash: str,expires_at: datetime) -> RefreshToken:
        async with self.db.begin():
            refresh_token = RefreshToken(
                user_id = user_id,
                token_hash = token_hash,
                expires_at = expires_at
            )
            self.db.add(refresh_token)
            await self.db.flush()

            return refresh_token
    
    async def rotate(self, old_token_hash: str, new_token_hash: str, expires_at: datetime) -> int | None:
        async with self.db.begin():
            statement = (
                select(RefreshToken)
                .where(RefreshToken.token_hash == old_token_hash)
                .with_for_update()
            )
            token = await self.db.scalar(statement)

            if token is None or token.revoked or token.expires_at <= datetime.now(timezone.utc):
                return None

            token.revoked = True
            refresh_token = RefreshToken(
                user_id=token.user_id,
                token_hash=new_token_hash,
                expires_at=expires_at
            )
            self.db.add(refresh_token)
            await self.db.flush()
            return token.user_id

    async def revoke(self,token_hash:str) -> bool: 
        async with self.db.begin():
            statement = (
                select(RefreshToken)
                .where(RefreshToken.token_hash == token_hash)
                .with_for_update()
            )
            token = await self.db.scalar(statement)
            
            if token is None:
                return False

            token.revoked = True
            await self.db.flush()

            return True


async def get_refresh_token_repository(db:AsyncSession = Depends(get_db)) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)