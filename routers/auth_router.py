from fastapi import APIRouter, Depends, Response

from schemas.auth_schema import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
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

@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: RefreshRequest,response: Response,service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    token = await service.refresh(request)
    response.headers["Cache-Control"] = "no-store"
    return token

@router.post("/logout", status_code=204)
async def logout(request: RefreshRequest,service: AuthService = Depends(get_auth_service)):
    await service.logout(request)
    return Response(status_code=204)