from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, func
from fastapi import Depends
from sqlalchemy.dialects.postgresql import insert

from schemas.pagination_schema import PostSortField, SortOrder
from schemas.post_schema import PostRequest, PostResponse, PostWithTags
from database import get_db
from models.post import Post
from models.user import User
from models.tag import Tag
from models.post_tag import post_tags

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
    
    async def find_all(self,page:int,size:int,sort:PostSortField,order:SortOrder,user_id:int|None,search:str|None,tag_id:int|None) -> tuple[list[PostResponse], int]:
        filters = []
        if user_id is not None:
            filters.append(Post.user_id == user_id)
        if search:
            filters.append(Post.title.ilike(f"%{search}%"))
        if tag_id is not None:
            filters.append(Post.tags.any(Tag.id == tag_id))
        offset = (page - 1) * size
        column = Post.title if sort == PostSortField.TITLE else Post.id
        ordering = column.desc() if order == SortOrder.DESC else column.asc()

        statement = select(Post).where(*filters).order_by(ordering,Post.id).offset(offset).limit(size)

        posts = (await self.db.scalars(statement)).all()

        total = await self.db.scalar(
            select(func.count()).select_from(Post).where(*filters)
        )

        return [PostResponse.model_validate(post) for post in posts], total or 0
    
    async def find_all_by_user_id(self, user_id: int) -> list[PostResponse]:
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
        async with self.db.begin():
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
    
    async def add_tag(self, post_id:int, tag_id:int) -> bool:
        async with self.db.begin():
            if not await self._check_post_and_tag(post_id,tag_id):
                return False

            statement = (
                insert(post_tags)
                .values(
                    post_id = post_id,
                    tag_id = tag_id
                )
                .on_conflict_do_nothing(
                    index_elements = ["post_id","tag_id"]
                )
            )

            await self.db.execute(statement)

            return True
    
    async def remove_tag(self, post_id:int,tag_id:int) -> bool:
        async with self.db.begin():
            if not await self._check_post_and_tag(post_id,tag_id):
                return False
            
            statement = (
                delete(post_tags)
                .where(
                    post_tags.c.post_id == post_id,
                    post_tags.c.tag_id == tag_id
                )
            )
            
            await self.db.execute(statement)
            return True
    
    async def find_all_with_tags(self) -> list[PostWithTags]:
        statement = (
            select(Post)
            .where(Post.tags.any())
            .options(selectinload(Post.tags))
            .order_by(Post.id)
        )
        posts = (await self.db.scalars(statement)).all()
        return [
            PostWithTags.model_validate(post)
            for post in posts
        ]
    
    async def find_all_by_tag_id(self, tag_id:int) -> list[PostWithTags]:
        statement = (
            select(Post)
            .join(Post.tags)
            .where(Tag.id == tag_id)
            .options(selectinload(Post.tags))
            .order_by(Post.id)
        )

        posts = (await self.db.scalars(statement)).all()

        return [
            PostWithTags.model_validate(post)
            for post in posts
        ]

    async def _check_post_and_tag(self, post_id:int, tag_id:int) -> bool:
        post = await self.db.scalar(
            select(Post.id)
            .where(Post.id == post_id)
            .with_for_update(read=True,key_share=True)
        )

        if post is None:
            return False

        tag = await self.db.scalar(
            select(Tag.id)
            .where(Tag.id == tag_id)
            .with_for_update(read=True,key_share=True)
        )

        return tag is not None
    
async def get_post_repository(db:AsyncSession = Depends(get_db)) -> PostRepository:
    return PostRepository(db)