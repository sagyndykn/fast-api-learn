from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100),nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    email: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    posts: Mapped[list["Post"]] = relationship(
        back_populates = "user",
        lazy="raise",
        cascade="save-update,merge,delete,delete-orphan",
        passive_deletes=True
    )