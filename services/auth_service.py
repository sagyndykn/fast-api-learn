from fastapi import Depends, HTTPException

from core.security import hash_password, verify_password, create_access_token
from repositories.auth_repository import AuthRepository, get_auth_repository
from schemas.auth_schema import LoginRequest, RegisterRequest, TokenResponse
from schemas.user_schema import UserResponse


class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repository = repository

    async def register(self, request: RegisterRequest) -> UserResponse:
        password_hash = await hash_password(request.password.get_secret_value())
        user = await self.repository.register(
            name=request.name,
            age=request.age,
            email=request.email,
            password_hash=password_hash
        )
        if user is None:
            raise HTTPException(409, "Email already exists")
        return UserResponse.model_validate(user)

    async def login(self, request: LoginRequest) -> TokenResponse:
        user = await self.repository.find_by_email(request.email)
        if user is None or user.password_hash is None:
            raise HTTPException(401, "Incorrect email or password")

        is_valid = await verify_password(
            request.password.get_secret_value(), user.password_hash
        )
        if not is_valid:
            raise HTTPException(401, "Incorrect email or password")

        return TokenResponse(access_token=create_access_token(user.id))


async def get_auth_service(
    repository: AuthRepository = Depends(get_auth_repository)
) -> AuthService:
    return AuthService(repository)
