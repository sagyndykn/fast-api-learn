from fastapi import APIRouter, Depends, Response

from schemas.auth_schema import LoginRequest, RegisterRequest, TokenResponse
from schemas.user_schema import UserResponse
from services.auth_service import AuthService, get_auth_service


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    request: RegisterRequest,
    service: AuthService = Depends(get_auth_service)
):
    return await service.register(request)


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    response: Response,
    service: AuthService = Depends(get_auth_service)
):
    token = await service.login(request)
    response.headers["Cache-Control"] = "no-store"
    return token
