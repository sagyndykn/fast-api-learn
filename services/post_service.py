from fastapi import Depends, HTTPException
from repositories.post_repository import PostRepository, get_post_repository

from schemas.post_schema import PostRequest,PostResponse, PostWithTags

class PostService:

    def __init__(self,repository: PostRepository):
        self.repository = repository
    
    async def create_post(self, user_id: int, request: PostRequest) -> PostResponse:
        post = await self.repository.save(user_id, request)

        if post is None:
            raise HTTPException(404,"User not found")
        
        return post
        
    async def get_all_posts(self) -> list[PostResponse]:
        return await self.repository.find_all()

    async def get_by_id(self,post_id:int) -> PostResponse:
        post = await self.repository.find_by_id(post_id)

        if post is None:
            raise HTTPException(404,"Post not found")
        
        return post

    async def get_all_by_user_id(self,user_id: int) -> list[PostResponse]:
        return await self.repository.find_all_by_user_id(user_id)
    
    async def update(self, post_id: int, request: PostRequest) -> PostResponse:
        post = await self.repository.update(post_id ,request) 

        if post is None:
            raise HTTPException(404,"Post not found")

        return post

    async def delete(self,post_id: int):
        deleted = await self.repository.delete(post_id) 

        if not deleted:
            raise HTTPException(404,"Post not found") 

    async def get_all_posts_with_tags(self) -> list[PostWithTags]:
        return await self.repository.find_all_with_tags()
    
    async def get_all_posts_by_tag_id(self,tag_id: int) -> list[PostWithTags]:
        return await self.repository.find_all_by_tag_id(tag_id)
        
    async def add_tag(self, post_id: int, tag_id: int) -> None:
        added = await self.repository.add_tag(post_id, tag_id)

        if not added:
            raise HTTPException(404, "Post or tag not found")


async def get_post_service(repository:PostRepository = Depends(get_post_repository)) -> PostService:
    return PostService(repository)