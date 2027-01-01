from fastapi import Depends
from exceptions.app_exceptions import UnauthorizedException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError

from core.security import get_token_user_id
from repositories.auth_repository import AuthRepository, get_auth_repository
from schemas.user_schema import UserResponse


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    repository: AuthRepository = Depends(get_auth_repository)
) -> UserResponse:
    credentials_error = UnauthorizedException(
        message="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )
    if credentials is None:
        raise credentials_error

    try:
        user_id = get_token_user_id(credentials.credentials)
    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise credentials_error

    user = await repository.find_by_id(user_id)
    if user is None or user.password_hash is None:
        raise credentials_error
    return UserResponse.model_validate(user)
