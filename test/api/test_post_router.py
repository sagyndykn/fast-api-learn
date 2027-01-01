

from fastapi.testclient import TestClient
from main import app 

client = TestClient(app)

def test_get_posts_invalid_page():
    response = client.get("/posts?page=0")
    assert response.status_code == 422
    assert response.json()["message"] == "Validation failed!"

