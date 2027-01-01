from fastapi import APIRouter, Depends, Response
from exceptions.app_exceptions import AccessDeniedException
from services.user_service import UserService, get_user_service
from schemas.user_schema import UserRequest, UserResponse
from dependencies.auth_dependency import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(request: UserRequest, service: UserService = Depends(get_user_service)):
    return await service.create_user(request)


@router.get("", response_model=list[UserResponse])
async def get_all_users(service: UserService = Depends(get_user_service)):
    return await service.get_all_users()


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserResponse = Depends(get_current_user)):
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, service: UserService = Depends(get_user_service)):
    return await service.get_user(user_id)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    request: UserRequest,
    service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    if current_user.id != user_id:
        raise AccessDeniedException("You can only update your own profile")
    return await service.update_user(user_id, request)


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    if current_user.id != user_id:
        raise AccessDeniedException("You can only delete your own profile")
    await service.delete_user(user_id)
    return Response(status_code=204)
