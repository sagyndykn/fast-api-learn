from fastapi import APIRouter, Depends, Response
from services.user_service import UserService,get_user_service
from schemas.user_schema import UserRequest,UserResponse

router = APIRouter(
    prefix = "/users",
    tags = ["Users"]
)

@router.post("",response_model = UserResponse,status_code = 201)
def create_user(request: UserRequest,service:UserService = Depends(get_user_service)):
    return service.create_user(request)

@router.get("", response_model=list[UserResponse],status_code=200)
def get_all_users(service:UserService = Depends(get_user_service)):
    return service.get_all_users()

@router.get("/{user_id}",response_model=UserResponse,status_code=200)
def get_user(user_id:int,service:UserService = Depends(get_user_service)):
    return service.get_user(user_id)

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, request: UserRequest,service:UserService = Depends(get_user_service)):
    return service.update_user(user_id,request)

@router.delete("/{user_id}",status_code=204)
def delete_user(user_id:int,service:UserService = Depends(get_user_service)):
    service.delete_user(user_id)
    return Response(status_code=204)
