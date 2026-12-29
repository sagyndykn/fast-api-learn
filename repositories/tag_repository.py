from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.tag import Tag
from schemas.tag_schema import TagRequest, TagResponse


class TagRepository:
    
    def __init__(self,db: AsyncSession) -> None:
        self.db = db

    async def save(self, request: TagRequest) -> TagResponse:
        async with self.db.begin():
            tag = Tag(name = request.name)
            self.db.add(tag)
            await self.db.flush()
            return TagResponse.model_validate(tag)

    async def find_all(self) -> list[TagResponse]:
        statement = select(Tag).order_by(Tag.id)

        tags = (await self.db.scalars(statement)).all()

        return [
            TagResponse.model_validate(tag)
            for tag in tags
        ]

    async def find_by_id(self, tag_id: int) -> TagResponse | None:
        tag = await self.db.get(Tag,tag_id)

        if tag is None:
            return None

        return TagResponse.model_validate(tag)

    async def update(self,tag_id:int,request:TagRequest) -> TagResponse | None:
        async with self.db.begin():
            tag = await self.db.get(Tag,tag_id,with_for_update=True)

            if tag is None:
                return None

            tag.name = request.name

            await self.db.flush()

            return TagResponse.model_validate(tag)


    async def delete(self, tag_id: int) -> bool:
        async with self.db.begin():
            tag = await self.db.get(Tag,tag_id,with_for_update=True)

            if tag is None:
                return False

            await self.db.delete(tag)

            return True
        
async def get_tag_repository(db: AsyncSession = Depends(get_db)) -> TagRepository:
    return TagRepository(db)