from fastapi import APIRouter, Depends, Response
from dependencies.role_dependency import require_admin
from schemas.tag_schema import TagRequest, TagResponse
from services.tag_service import TagService, get_tag_service

router = APIRouter(prefix="/tags", tags=["Tags"])


@router.post("", response_model=TagResponse, status_code=201,dependencies=[Depends(require_admin)])
async def create_tag(request: TagRequest, service: TagService = Depends(get_tag_service)):
    return await service.create_tag(request)


@router.get("", response_model=list[TagResponse])
async def get_all_tags(service: TagService = Depends(get_tag_service)):
    return await service.get_all()


@router.get("/{tag_id}", response_model=TagResponse)
async def get_tag(tag_id: int, service: TagService = Depends(get_tag_service)):
    return await service.get_by_id(tag_id)


@router.put("/{tag_id}", response_model=TagResponse,dependencies=[Depends(require_admin)])
async def update_tag(tag_id: int, request: TagRequest, service: TagService = Depends(get_tag_service)):
    return await service.update_tag(tag_id, request)


@router.delete("/{tag_id}", status_code=204,dependencies=[Depends(require_admin)])
async def delete_tag(tag_id: int, service: TagService = Depends(get_tag_service)):
    await service.delete(tag_id)
    return Response(status_code=204)
