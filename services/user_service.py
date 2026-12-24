from fastapi import Depends, HTTPException

from repositories.user_repository import(
    UserRepository,
    get_user_repository
)

from schemas.user_schema import UserRequest,UserResponse

class UserService:
    def __init__(self,repository: UserRepository):
        self.repository = repository

    async def create_user(self,request:UserRequest) -> UserResponse:
        return await self.repository.save(request)
    
    async def get_all_users(self) -> list[UserResponse]:
        return await self.repository.find_all()
    
    async def get_user(self,user_id:int) -> UserResponse:
        user = await self.repository.find_by_id(user_id)

        if user is None:
            raise HTTPException(404,"User not found")
        
        return user

    async def update_user(self,user_id:int,request:UserRequest) -> UserResponse:
        user = await self.repository.update(user_id,request)
        
        if user is None:
            raise HTTPException(404,"User not found")

        return user
    
    async def delete_user(self,user_id:int) -> None:
        deleted = await self.repository.delete(user_id)

        if not deleted:
            raise HTTPException(404,"User not found")

async def get_user_service(repository:UserRepository = Depends(get_user_repository)) -> UserService:
    return UserService(repository)