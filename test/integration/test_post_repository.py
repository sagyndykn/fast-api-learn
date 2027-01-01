import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.post_repository import PostRepository
from schemas.post_schema import PostRequest


pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


async def test_save_and_find_post(db_session: AsyncSession, user_id: int):
    repository = PostRepository(db_session)
    request = PostRequest(title="Integration post", content="Post content")

    saved = await repository.save(user_id, request)
    assert saved is not None
    assert saved.user_id == user_id

    found = await repository.find_by_id(saved.id)
    assert found == saved
    assert found.title == request.title
    assert found.content == request.content


async def test_update_and_delete_post(db_session: AsyncSession, user_id: int):
    repository = PostRepository(db_session)
    saved = await repository.save(
        user_id, PostRequest(title="Original", content="Original content")
    )
    assert saved is not None

    updated = await repository.update(
        saved.id, PostRequest(title="Updated", content="Updated content")
    )
    assert updated is not None
    assert updated.title == "Updated"
    assert updated.content == "Updated content"
    assert await repository.find_by_id(saved.id) == updated

    assert await repository.delete(saved.id) is True
    assert await repository.find_by_id(saved.id) is None
    assert await repository.delete(saved.id) is False


async def test_save_post_for_missing_user(db_session: AsyncSession):
    repository = PostRepository(db_session)

    result = await repository.save(
        -1, PostRequest(title="Missing user", content="Test content")
    )

    assert result is None
