from fastapi import APIRouter, Depends, Query, Response
from dependencies.auth_dependency import get_current_user
from schemas.pagination_schema import PageResponse, PostSortField, SortOrder
from schemas.user_schema import UserResponse
from services.post_service import PostService,get_post_service
from schemas.post_schema import PostRequest,PostResponse, PostWithTags

router = APIRouter(
    prefix = "/posts",
    tags = ["Posts"]
)

@router.post("",response_model=PostResponse,status_code=201)
async def create_post(request: PostRequest,current_user: UserResponse = Depends(get_current_user),service:PostService = Depends(get_post_service)) -> PostResponse:
    return await service.create_post(current_user.id, request)

@router.get("",response_model=PageResponse[PostResponse])
async def get_all_posts(service:PostService = Depends(get_post_service),
                        page: int = Query(default=1,ge=1),
                        size: int = Query(default=10,ge=1,le=100),
                        sort:PostSortField = Query(default=PostSortField.ID),
                        order:SortOrder = Query(default=SortOrder.ASC),
                        user_id:int | None = Query(default=None,ge=1),
                        search: str | None = Query(default=None,min_length=1,max_length=200),
                        tag_id:int | None = Query(default=None,ge=1)) -> PageResponse[PostResponse]:
    return await service.get_all_posts(page,size,sort,order,user_id,search,tag_id)

@router.get("/with-tags")
async def get_all_posts_with_tags(service:PostService = Depends(get_post_service)) -> list[PostWithTags]:
    return await service.get_all_posts_with_tags()

@router.get("/{post_id}",response_model=PostResponse)
async def get_by_id(post_id: int,service:PostService = Depends(get_post_service)):
    return await service.get_by_id(post_id)

@router.get("/user/{user_id}", response_model=list[PostResponse])
async def get_all_by_user_id(user_id: int, service: PostService = Depends(get_post_service)):
    return await service.get_all_by_user_id(user_id)

@router.put("/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, request: PostRequest,current_user: UserResponse = Depends(get_current_user) ,service: PostService = Depends(get_post_service)):
    return await service.update(post_id, current_user, request)

@router.delete("/{post_id}",status_code=204)
async def delete_post(post_id: int, current_user: UserResponse = Depends(get_current_user),service:PostService = Depends(get_post_service)):
    await service.delete(post_id,current_user)
    return Response(status_code=204)

@router.get("/tag/{tag_id}")
async def get_all_posts_by_tag_id(tag_id: int,service:PostService = Depends(get_post_service)) -> list[PostWithTags]:
    return await service.get_all_posts_by_tag_id(tag_id)

@router.post("/{post_id}/tags/{tag_id}", status_code=204)
async def add_tag(
    post_id: int,
    tag_id: int,
    current_user: UserResponse = Depends(get_current_user),
    service: PostService = Depends(get_post_service)
):
    await service.add_tag(post_id, tag_id, current_user)
    return Response(status_code=204)
