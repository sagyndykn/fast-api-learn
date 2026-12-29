from sqlalchemy import String,Index,text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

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
    password_hash: Mapped[str | None] = mapped_column(String(255),nullable=True)
    posts: Mapped[list["Post"]] = relationship(
        back_populates = "user",
        lazy="raise",
        cascade="save-update,merge,delete,delete-orphan",
        passive_deletes=True
    )