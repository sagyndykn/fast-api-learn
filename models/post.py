from sqlalchemy import String,Text,ForeignKey
from sqlalchemy.orm import mapped_column,Mapped,relationship
from database import Base 

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id",ondelete="CASCADE"),
        index = True
    )
    user: Mapped["User"] = relationship(
        back_populates="posts",
        lazy="raise"
    )
