from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
def test_login_returns_token():
    response = client.post("/users/login", json={
        "user_id": 1,
        "password": "abc123"
    })
    assert response.status_code == 200
    data = response.json()
    data = response.json()

    assert "user" in data
    assert "token" in data["user"]
    

def test_invalid_token_rejected():
    response = client.get("/snippets/snippets/own", headers={
        "Authorization": "Bearer invalidtoken"
    })
    assert response.status_code == 401
    
    
def test_user_cannot_access_another_users_snippets():
    login = client.post("/users/login", json={
        "user_id": 1,
        "password": "abc123"
    })
    token = login.json()["user"]["token"]
    response = client.delete("/snippets/snippets/2", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 404