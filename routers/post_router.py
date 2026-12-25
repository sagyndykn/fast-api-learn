from fastapi import APIRouter, Depends, Response
from services.post_service import PostService,get_post_service
from schemas.post_schema import PostRequest,PostResponse

router = APIRouter(
    prefix = "/posts",
    tags = ["Posts"]
)

@router.post("/{user_id}",response_model=PostResponse,status_code=201)
async def create_post(user_id: int,request: PostRequest,service:PostService = Depends(get_post_service)):
    return await service.create_post(user_id, request)

@router.get("",response_model=list[PostResponse])
async def get_all_posts(service:PostService = Depends(get_post_service)):
    return await service.get_all_posts()

@router.get("/{post_id}",response_model=PostResponse)
async def get_by_id(post_id: int,service:PostService = Depends(get_post_service)):
    return await service.get_by_id(post_id)

@router.get("/user/{user_id}", response_model=list[PostResponse])
async def get_all_by_user_id(user_id: int, service: PostService = Depends(get_post_service)):
    return await service.get_all_by_user_id(user_id)

@router.put("/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, request: PostRequest, service: PostService = Depends(get_post_service)):
    return await service.update(post_id, request)

@router.delete("/{post_id}",status_code=204)
async def delete_post(post_id: int,service:PostService = Depends(get_post_service)):
    await service.delete(post_id)
    return Response(status_code=204)
