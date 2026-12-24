from fastapi import Depends
from schemas.user_schema import UserRequest,UserResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.user import User

class UserRepository:

    def __init__(self,db:AsyncSession):
        self.db = db
    

    async def save(self,request:UserRequest) -> UserResponse:
        async with self.db.begin():
            user = User(
                name = request.name,
                age = request.age,
                email = request.email
            )
        
            self.db.add(user)
            await self.db.flush()

            return UserResponse.model_validate(user)

    async def find_all(self) -> list[UserResponse]:
        statement = select(User).order_by(User.id)
        users = (await self.db.scalars(statement)).all()
        
        return [
            UserResponse.model_validate(user)
            for user in users
        ]
    
    async def find_by_id(self,user_id:int) -> UserResponse | None:
        user = await self.db.get(User,user_id)

        if user is None:
            return None
        
        return UserResponse.model_validate(user)
    
    async def update(self,user_id:int,request:UserRequest) -> UserResponse | None:
        async with self.db.begin():
            user = await self.db.get(
                User,user_id,with_for_update=True
            )
            
            if user is None:
                return None
            
            user.name = request.name
            user.age = request.age
            user.email = request.email
            await self.db.flush()
            return UserResponse.model_validate(user)
    
    async def delete(self,user_id:int) -> bool:
        async with self.db.begin():
            user = await self.db.get(
                User,user_id,with_for_update=True
            )

            if user is None:
                return False

            await self.db.delete(user)

            return True

async def get_user_repository(db:AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)