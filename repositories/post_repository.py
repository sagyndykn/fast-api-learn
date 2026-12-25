from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import Depends

from schemas.post_schema import PostRequest, PostResponse
from database import get_db
from models.post import Post
from models.user import User

class PostRepository:

    def __init__(self,db:AsyncSession):
        self.db = db
    
    async def save(self ,user_id: int,request: PostRequest) -> PostResponse | None:
        async with self.db.begin():
            user = await self.db.get(
                User,user_id,with_for_update=True
            )

            if user is None:
                return None
            
            post = Post(
                title = request.title,
                content = request.content,
                user_id = user.id
            )

            self.db.add(post)
            await self.db.flush()
            return PostResponse.model_validate(post)
    
    async def find_all(self) -> list[PostResponse]:
        statement = select(Post).order_by(Post.id)

        posts = (await self.db.scalars(statement)).all()

        return [
            PostResponse.model_validate(post)
            for post in posts
        ]
    
    async def find_all_by_user_id(self, user_id: int) -> list[PostResponse] | None:
        statement = (
            select(Post)
            .where(Post.user_id == user_id)
            .order_by(Post.id)
        )
        
        posts = (await self.db.scalars(statement)).all()
        
        return [
            PostResponse.model_validate(post)
            for post in posts
        ]

    async def find_by_id(self,post_id:int) -> PostResponse | None:
        post = await self.db.get(Post, post_id)

        if post is None:
            return None

        return PostResponse.model_validate(post)
    
    async def update(self, post_id: int, request: PostRequest) -> PostResponse | None:
        async with self.db.begin():
            post = await self.db.get(Post, post_id,with_for_update=True)

            if post is None:
                return None
            
            post.title = request.title
            post.content = request.content

            await self.db.flush()

            return PostResponse.model_validate(post)

    async def delete(self, post_id: int) -> bool:
        async with self.db.begin():
            post = await self.db.get(Post, post_id,with_for_update=True)

            if post is None:
                return False
            
            await self.db.delete(post)

            return True

async def get_post_repository(db:AsyncSession = Depends(get_db)) -> PostRepository:
    return PostRepository(db)