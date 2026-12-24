from fastapi import Depends, HTTPException

from repositories.user_repository import(
    UserRepository,
    get_user_repository
)

from schemas.user_schema import UserRequest,UserResponse

class UserService:
    def __init__(self,repository: UserRepository):
        self.repository = repository

    def create_user(self,request:UserRequest) -> UserResponse:
        return self.repository.save(request)
    
    def get_all_users(self) -> list[UserResponse]:
        return self.repository.find_all()
    
    def get_user(self,user_id:int) -> UserResponse:
        user = self.repository.find_by_id(user_id)

        if user is None:
            raise HTTPException(404,"User not found")
        
        return user

    def update_user(self,user_id:int,request:UserRequest) -> UserResponse:
        user = self.repository.update(user_id,request)
        
        if user is None:
            raise HTTPException(404,"User not found")

        return user
    
    def delete_user(self,user_id:int) -> UserResponse:
        deleted = self.repository.delete(user_id)

        if not deleted:
            raise HTTPException(404,"User not found")

def get_user_service(repository:UserRepository = Depends(get_user_repository)) -> UserService:
    return UserService(repository)