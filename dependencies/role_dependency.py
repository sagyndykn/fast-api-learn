from fastapi import Depends, HTTPException
from dependencies.auth_dependency import get_current_user
from schemas.user_schema import UserResponse
from models.user_role import UserRole

async def require_admin(current_user:UserResponse = Depends(get_current_user)) -> UserResponse:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(403,"Access denied")
    
    return current_user