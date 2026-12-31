from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from starlette.concurrency import run_in_threadpool
import hashlib
import secrets

from core.config import settings


password_hasher = PasswordHash.recommended()
ALGORITHM = "HS256"


async def hash_password(password: str) -> str:
    return await run_in_threadpool(password_hasher.hash, password)


async def verify_password(password: str, password_hash: str) -> bool:
    return await run_in_threadpool(password_hasher.verify, password, password_hash)


def create_access_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    }
    return jwt.encode(
        payload, settings.jwt_secret_key.get_secret_value(), algorithm=ALGORITHM
    )

def create_refresh_token() -> str:
    return secrets.token_urlsafe(32)

def hash_refresh_token(token:str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def get_token_user_id(token: str) -> int:
    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[ALGORITHM],
        options={"require": ["sub", "exp"]}
    )
    return int(payload["sub"])
