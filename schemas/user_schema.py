from pydantic import BaseModel, Field, ConfigDict, EmailStr
from schemas.post_schema import PostResponse


class UserBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=0, le=150)


class UserRequest(UserBase):
    email: EmailStr | None = None


class UserResponse(UserRequest):
    id: int

    model_config = ConfigDict(from_attributes=True)


class UserWithPosts(UserResponse):
    posts: list[PostResponse]