from datetime import datetime, timedelta, timezone
from fastapi import Depends
from exceptions.app_exceptions import ConflictException, UnauthorizedException

from core.config import settings
from core.security import create_refresh_token, hash_password, hash_refresh_token, verify_password, create_access_token
from repositories.auth_repository import AuthRepository, get_auth_repository
from repositories.refresh_token_repository import RefreshTokenRepository, get_refresh_token_repository
from schemas.auth_schema import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from schemas.user_schema import UserResponse


class AuthService:
    def __init__(self, auth_repository: AuthRepository, refresh_token_repository: RefreshTokenRepository):
        self.auth_repository = auth_repository
        self.refresh_token_repository = refresh_token_repository

    async def register(self, request: RegisterRequest) -> UserResponse:
        password_hash = await hash_password(request.password.get_secret_value())
        user = await self.auth_repository.register(
            name=request.name,
            age=request.age,
            email=request.email,
            password_hash=password_hash
        )
        if user is None:
            raise ConflictException("Email already exists")
        return UserResponse.model_validate(user)

    async def login(self, request: LoginRequest) -> TokenResponse:
        user = await self.auth_repository.find_by_email(request.email)
        if user is None or user.password_hash is None:
            raise UnauthorizedException("Incorrect email or password")

        is_valid = await verify_password(
            request.password.get_secret_value(), user.password_hash
        )
        if not is_valid:
            raise UnauthorizedException("Incorrect email or password")

        access_token=create_access_token(user.id)
        refresh_token= create_refresh_token()
        token_hash = hash_refresh_token(refresh_token)
        expires_at = datetime.now(timezone.utc) + timedelta(
            days = settings.refresh_token_expire_days
        )

        await self.refresh_token_repository.save(
            user.id,token_hash,expires_at
        )

        return TokenResponse(access_token=access_token,refresh_token=refresh_token)

    async def refresh(self, request: RefreshRequest) -> TokenResponse:
        old_token_hash = hash_refresh_token(request.refresh_token)
        new_refresh_token = create_refresh_token()
        new_token_hash = hash_refresh_token(new_refresh_token)
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.refresh_token_expire_days
        )

        user_id = await self.refresh_token_repository.rotate(
            old_token_hash, new_token_hash, expires_at
        )
        if user_id is None:
            raise UnauthorizedException("Invalid or expired refresh token")

        return TokenResponse(
            access_token=create_access_token(user_id),
            refresh_token=new_refresh_token
        )

    async def logout(self, request: RefreshRequest) -> None:
        token_hash = hash_refresh_token(request.refresh_token)
    
        await self.refresh_token_repository.revoke(token_hash)


async def get_auth_service(
    auth_repository: AuthRepository = Depends(get_auth_repository),
    refresh_token_repository: RefreshTokenRepository = Depends(get_refresh_token_repository)
) -> AuthService:
    return AuthService(auth_repository,refresh_token_repository)
