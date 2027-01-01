import pytest
from unittest.mock import AsyncMock

from exceptions.app_exceptions import NotFoundException
from repositories.post_repository import PostRepository
from services.post_service import PostService
from schemas.post_schema import PostResponse

@pytest.mark.asyncio
async def test_get_by_id_success():
    repository = AsyncMock(spec=PostRepository)

    repository.find_by_id.return_value = PostResponse(
        id=1,
        user_id=1,
        title="Test title",
        content="Test content"
    )

    service = PostService(repository)
    result = await service.get_by_id(1)
    assert result.id == 1
    assert result.title == "Test title"

    repository.find_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_get_by_id_not_found():
    repository = AsyncMock(spec=PostRepository)
    repository.find_by_id.return_value = None

    service = PostService(repository)

    with pytest.raises(NotFoundException, match="Post not found"):
        await service.get_by_id(999)

    repository.find_by_id.assert_awaited_once_with(999)
