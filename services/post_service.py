import math
from fastapi import Depends
from exceptions.app_exceptions import AccessDeniedException, NotFoundException
from models.user_role import UserRole
from repositories.post_repository import PostRepository, get_post_repository

from schemas.pagination_schema import PageResponse, PostSortField, SortOrder
from schemas.post_schema import PostRequest,PostResponse, PostWithTags
from schemas.user_schema import UserResponse

class PostService:

    def __init__(self,repository: PostRepository):
        self.repository = repository
    
    async def create_post(self, user_id: int, request: PostRequest) -> PostResponse:
        post = await self.repository.save(user_id, request)

        if post is None:
            raise NotFoundException("User not found")
        
        return post
        
    async def get_all_posts(self, page:int, size:int, sort:PostSortField, order:SortOrder, user_id: int | None,search: str | None,tag_id:int|None) -> PageResponse[PostResponse]:
        posts ,total = await self.repository.find_all(page,size,sort,order,user_id,search,tag_id)
        return PageResponse(
            items=posts,
            page=page,
            size=size,
            total=total,
            total_pages=math.ceil(total/size)
        )

    async def get_by_id(self,post_id:int) -> PostResponse:
        post = await self.repository.find_by_id(post_id)

        if post is None:
            raise NotFoundException("Post not found")
        
        return post

    async def get_all_by_user_id(self,user_id: int) -> list[PostResponse]:
        return await self.repository.find_all_by_user_id(user_id)
    
    async def update(self, post_id: int, current_user:UserResponse, request: PostRequest) -> PostResponse:
        await self._check_owner(post_id,current_user)
        
        post = await self.repository.update(post_id , request) 

        if post is None:
            raise NotFoundException("Post not found")

        return post

    async def delete(self,post_id: int, current_user:UserResponse) -> None:
        if current_user.role != UserRole.ADMIN:
            await self._check_owner(post_id,current_user)

        deleted = await self.repository.delete(post_id) 

        if not deleted:
            raise NotFoundException("Post not found") 

    async def get_all_posts_with_tags(self) -> list[PostWithTags]:
        return await self.repository.find_all_with_tags()
    
    async def get_all_posts_by_tag_id(self,tag_id: int) -> list[PostWithTags]:
        return await self.repository.find_all_by_tag_id(tag_id)
        
    async def add_tag(self, post_id: int, tag_id: int, current_user:UserResponse) -> None:
        await self._check_owner(post_id,current_user)

        added = await self.repository.add_tag(post_id, tag_id)

        if not added:
            raise NotFoundException("Post or tag not found")
    
    async def _check_owner(self, post_id: int, current_user:UserResponse) -> None: 
        post = await self.get_by_id(post_id)    

        if post.user_id != current_user.id: 
            raise AccessDeniedException()

async def get_post_service(repository:PostRepository = Depends(get_post_repository)) -> PostService:
    return PostService(repository)