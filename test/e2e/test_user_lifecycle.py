from uuid import uuid4

import pytest
from httpx import AsyncClient


pytestmark = [pytest.mark.e2e, pytest.mark.integration, pytest.mark.asyncio]


async def test_user_post_lifecycle(client: AsyncClient):
    email = f"e2e-{uuid4().hex}@example.com"
    password = "test-password-123"
    credentials = {"email": email, "password": password}

    response = await client.post("/auth/register", json={
        "name": "E2E Test User", "age": 22, **credentials
    })
    assert response.status_code == 201
    user = response.json()
    assert user["role"] == "USER"
    assert "password_hash" not in user

    response = await client.post("/auth/login", json=credentials)
    assert response.status_code == 200
    tokens = response.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    response = await client.get("/users/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["id"] == user["id"]

    post_request = {"title": "E2E post", "content": "Original content"}
    response = await client.post("/posts", json=post_request)
    assert response.status_code == 401

    response = await client.post("/posts", json=post_request, headers=headers)
    assert response.status_code == 201
    post = response.json()
    assert post["user_id"] == user["id"]
    post_path = f"/posts/{post['id']}"

    response = await client.get(post_path)
    assert response.status_code == 200
    assert response.json() == post

    response = await client.get("/posts", params={"user_id": user["id"]})
    assert response.status_code == 200
    assert response.json()["items"] == [post]
    assert response.json()["total"] == 1

    updated_request = {"title": "Updated E2E post", "content": "Updated content"}
    response = await client.put(post_path, json=updated_request, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == updated_request["title"]
    assert response.json()["content"] == updated_request["content"]

    response = await client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"]
    })
    assert response.status_code == 200
    new_tokens = response.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]
    new_headers = {"Authorization": f"Bearer {new_tokens['access_token']}"}

    response = await client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"]
    })
    assert response.status_code == 401

    response = await client.delete(post_path, headers=new_headers)
    assert response.status_code == 204
    response = await client.get(post_path)
    assert response.status_code == 404

    response = await client.post("/auth/logout", json={
        "refresh_token": new_tokens["refresh_token"]
    })
    assert response.status_code == 204

    response = await client.post("/auth/refresh", json={
        "refresh_token": new_tokens["refresh_token"]
    })
    assert response.status_code == 401
