from fastapi import Depends
from schemas.user_schema import UserRequest,UserResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models.user import User

class UserRepository:

    def __init__(self,db:Session):
        self.db = db
    

    def save(self,request:UserRequest) -> UserResponse:
        with self.db.begin():
            user = User(
                name = request.name,
                age = request.age,
                email = request.email
            )
        
            self.db.add(user)
            self.db.flush()

            return UserResponse.model_validate(user)

    def find_all(self) -> list[UserResponse]:
        statement = select(User).order_by(User.id)
        users = self.db.scalars(statement).all()
        
        return [
            UserResponse.model_validate(user)
            for user in users
        ]
    
    def find_by_id(self,user_id) -> UserResponse | None:
        user = self.db.get(User,user_id)

        if user is None:
            return None
        
        return UserResponse.model_validate(user)
    
    def update(self,user_id:int,request:UserRequest) -> UserResponse | None:
        with self.db.begin():
            user = self.db.get(
                User,user_id,with_for_update=True
            )
            
            if user is None:
                return None
            
            user.name = request.name
            user.age = request.age
            user.email = request.email
            self.db.flush()
            return UserResponse.model_validate(user)
    
    def delete(self,user_id:int) -> bool:
        with self.db.begin():
            user = self.db.get(
                User,user_id,with_for_update=True
            )

            if user is None:
                return False

            self.db.delete(user)

            return True

def get_user_repository(db:Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)