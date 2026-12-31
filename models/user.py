from sqlalchemy import String,Index,text,Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.refresh_token import RefreshToken
from models.user_role import UserRole

class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        Index(
            "uq_users_email_lower",
            text("lower(email)"),
            unique=True
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100),nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    email: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        default=UserRole.USER,
        server_default=UserRole.USER.value,
        nullable=False
    )
    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(
        back_populates = "user",
        lazy="raise",
        cascade="save-update,merge,delete,delete-orphan",
        passive_deletes=True
    )
    password_hash: Mapped[str | None] = mapped_column(String(255),nullable=True)
    posts: Mapped[list["Post"]] = relationship(
        back_populates = "user",
        lazy="raise",
        cascade="save-update,merge,delete,delete-orphan",
        passive_deletes=True
    )