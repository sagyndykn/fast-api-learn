from fastapi import Depends
from exceptions.app_exceptions import NotFoundException
from repositories.tag_repository import TagRepository, get_tag_repository
from schemas.tag_schema import TagRequest, TagResponse

class TagService:
    
    def __init__(self,repository:TagRepository) -> None:
        self.repository = repository

    async def create_tag(self, request: TagRequest) -> TagResponse:    
        return await self.repository.save(request)
    
    async def get_all(self) -> list[TagResponse]:
        return await self.repository.find_all()

    async def get_by_id(self, tag_id: int) -> TagResponse:
        tag = await self.repository.find_by_id(tag_id)

        if tag is None:
            raise NotFoundException("Tag not found")
        
        return tag

    async def update_tag(self,tag_id: int,request:TagRequest) -> TagResponse:
        tag = await self.repository.update(tag_id, request)
        
        if tag is None:
            raise NotFoundException("Tag not found")
        
        return tag

    async def delete(self,tag_id: int) -> None:
        deleted = await self.repository.delete(tag_id)
        
        if not deleted:
            raise NotFoundException("Tag not found")
    
async def get_tag_service(repository:TagRepository = Depends(get_tag_repository)) -> TagService:
    return TagService(repository)